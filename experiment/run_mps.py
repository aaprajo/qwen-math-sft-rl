"""Run a book training/eval script unchanged, with two Apple-Silicon (MPS) additions.

1. Frees the MPS allocator cache after every optimizer step (reduces fragmentation OOMs).
2. Samples MPS driver memory in a background thread and prints the peak at exit
   (the book scripts only report CUDA memory).
3. With RUN_MPS_GRAD_CKPT=1, gradient checkpointing per Qwen3 block (same gradients, less memory).
4. With RUN_MPS_PAD_TO=128, length bucketing of no-cache forward passes (stops the MPS
   per-shape memory leak; same logits for the real tokens).
5. With RUN_MPS_MEMLOG=path.csv, a per-optimizer-step memory trace.

Usage, from the script's own directory (so its relative paths still work):
    uv run ../../experiment/run_mps.py rlvr_grpo_original_no_kl.py --steps 10 ...
"""

import atexit
import os
import runpy
import sys
import threading
import time
from pathlib import Path

import torch
from torch.optim.optimizer import register_optimizer_step_post_hook

SAMPLE_EVERY_S = 0.25
_peak = {"driver": 0, "allocated": 0}
_stop = threading.Event()


def _sample():
    while not _stop.is_set():
        _peak["driver"] = max(_peak["driver"], torch.mps.driver_allocated_memory())
        _peak["allocated"] = max(_peak["allocated"], torch.mps.current_allocated_memory())
        time.sleep(SAMPLE_EVERY_S)


def _report():
    _stop.set()
    gb = 1024**3
    print(
        f"\n[run_mps] Peak MPS driver memory: {_peak['driver'] / gb:.2f} GB; "
        f"peak tensor memory: {_peak['allocated'] / gb:.2f} GB",
        flush=True,
    )


_MEMLOG = os.environ.get("RUN_MPS_MEMLOG")  # optional CSV path: per-step memory trace
_step = {"n": 0}


def _empty_cache_hook(optimizer, args, kwargs):
    gb = 1024**3
    before = torch.mps.driver_allocated_memory()
    torch.mps.empty_cache()
    _step["n"] += 1
    if _MEMLOG:
        with open(_MEMLOG, "a", encoding="utf-8") as f:
            f.write(
                f"{_step['n']},{torch.mps.current_allocated_memory() / gb:.3f},"
                f"{before / gb:.3f},{torch.mps.driver_allocated_memory() / gb:.3f}\n"
            )


def enable_grad_checkpointing():
    """Recompute each Qwen3 TransformerBlock in backward instead of storing its activations.

    Same math and gradients; only memory and speed change. Applies only to forward passes
    with gradients enabled and no KV cache (training / log-prob passes), never to generation.
    """
    from torch.utils.checkpoint import checkpoint

    from reasoning_from_scratch.qwen3 import TransformerBlock

    original_forward = TransformerBlock.forward

    def forward(self, x, mask, cos, sin, start_pos=0, cache=None):
        if cache is None and torch.is_grad_enabled():
            def block_fn(x_):
                return original_forward(self, x_, mask, cos, sin, start_pos=start_pos, cache=None)[0]
            return checkpoint(block_fn, x, use_reentrant=False), None
        return original_forward(self, x, mask, cos, sin, start_pos=start_pos, cache=cache)

    TransformerBlock.forward = forward


def enable_length_bucketing(multiple):
    """Pad no-cache Qwen3 forward passes to a multiple of `multiple` tokens; slice logits back.

    MPS keeps memory per distinct input shape that empty_cache() does not free, so training on
    sequences of ever-changing length leaks ~0.3 GB/step. Padding goes at the end and attention
    is causal, so the real positions' logits are unchanged. Cached (generation) calls are untouched.
    """
    from reasoning_from_scratch.qwen3 import Qwen3Model

    original_forward = Qwen3Model.forward

    def forward(self, in_idx, cache=None):
        num_tokens = in_idx.shape[1]
        padded = -(-num_tokens // multiple) * multiple
        if cache is not None or padded == num_tokens:
            return original_forward(self, in_idx, cache=cache)
        pad = in_idx.new_zeros((in_idx.shape[0], padded - num_tokens))
        logits = original_forward(self, torch.cat([in_idx, pad], dim=1), cache=None)
        return logits[:, :num_tokens]

    Qwen3Model.forward = forward


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    script = Path(sys.argv[1]).resolve()
    sys.argv = [str(script)] + sys.argv[2:]
    sys.path.insert(0, str(script.parent))

    if os.environ.get("RUN_MPS_GRAD_CKPT") == "1":
        enable_grad_checkpointing()
        print("[run_mps] Gradient checkpointing enabled for Qwen3 TransformerBlocks", flush=True)

    pad_to = int(os.environ.get("RUN_MPS_PAD_TO", "0"))
    if pad_to > 0:
        enable_length_bucketing(pad_to)
        print(f"[run_mps] Padding no-cache forward passes to multiples of {pad_to} tokens", flush=True)

    if torch.backends.mps.is_available():
        register_optimizer_step_post_hook(_empty_cache_hook)
        threading.Thread(target=_sample, daemon=True).start()
        atexit.register(_report)

    runpy.run_path(str(script), run_name="__main__")


if __name__ == "__main__":
    main()

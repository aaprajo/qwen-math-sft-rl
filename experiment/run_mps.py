"""Run a book training/eval script unchanged, with two Apple-Silicon (MPS) additions.

1. Frees the MPS allocator cache after every optimizer step (reduces fragmentation OOMs).
2. Samples MPS driver memory in a background thread and prints the peak at exit
   (the book scripts only report CUDA memory).

Usage, from the script's own directory (so its relative paths still work):
    uv run ../../experiment/run_mps.py rlvr_grpo_original_no_kl.py --steps 10 ...
"""

import atexit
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


def _empty_cache_hook(optimizer, args, kwargs):
    torch.mps.empty_cache()


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    script = Path(sys.argv[1]).resolve()
    sys.argv = [str(script)] + sys.argv[2:]
    sys.path.insert(0, str(script.parent))

    if torch.backends.mps.is_available():
        register_optimizer_step_post_hook(_empty_cache_hook)
        threading.Thread(target=_sample, daemon=True).start()
        atexit.register(_report)

    runpy.run_path(str(script), run_name="__main__")


if __name__ == "__main__":
    main()

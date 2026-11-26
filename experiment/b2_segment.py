"""Run steps [start, start + steps) of the book's olmo3_style.py GRPO as one process (Arm B2).

Why: the full 50-step run (Phase 10, first attempt) grew MPS memory to 26 GB on this 24 GB Mac, swapped
until the disk was full, and was killed at step 25 after 92 min. Steps averaged 214 s, so 50 steps would
also have hit the 3-hour kill. Running the same training in short segments, each a fresh process,
resets the leaked MPS memory and keeps every process far under 3 hours.

What stays the same as one continuous run: the book's own `train_rlvr_grpo` does all the training, with
the same arguments; problem k of the MATH training set is used at global step k (the data is passed as
`math_data[start:]`, and the script indexes it with `step + attempt`); model weights and AdamW state
carry over between segments. What differs: the random stream restarts each segment
(seed 42 + start), and the old-model copy is made from the same weights either way.

Also: frees the MPS cache after every group sampled (active sampling can draw up to 8 groups per update),
renumbers the logged steps to global step numbers, and writes sample logs at global multiples of 10.

Run from ch07/03_rlvr_grpo_scripts_advanced through experiment/run_mps.py, e.g.
  uv run ../../experiment/run_mps.py ../../experiment/b2_segment.py --start 0 --steps 5 \
      --total_steps 50 --out_model <seg.pth> --opt_state <opt.pth>
"""
import argparse
import os
import sys
from pathlib import Path

import torch

SCRIPT_DIR = Path.cwd() / "7_7_improvements"
sys.path.insert(0, str(SCRIPT_DIR))
import olmo3_style as book  # noqa: E402

from reasoning_from_scratch.ch02 import get_device  # noqa: E402
from reasoning_from_scratch.ch03 import load_model_and_tokenizer, load_tokenizer_only  # noqa: E402
from reasoning_from_scratch.qwen3 import QWEN_CONFIG_06_B, Qwen3Model  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--start", type=int, required=True, help="global steps already done")
    p.add_argument("--steps", type=int, required=True, help="steps in this segment")
    p.add_argument("--total_steps", type=int, default=50)
    p.add_argument("--init_model", default=None, help="weights after step `start` (omit at start 0)")
    p.add_argument("--opt_state", required=True, help="AdamW state file: read if present, then rewritten")
    p.add_argument("--out_model", required=True)
    p.add_argument("--num_rollouts", type=int, default=4)
    p.add_argument("--max_new_tokens", type=int, default=512)
    args = p.parse_args()

    torch.manual_seed(42 + args.start)
    device = get_device()
    if args.init_model:
        tokenizer = load_tokenizer_only(which_model="base")
        model = Qwen3Model(QWEN_CONFIG_06_B)
        model.load_state_dict(torch.load(args.init_model, map_location="cpu"))
        model.to(device)
    else:
        model, tokenizer = load_model_and_tokenizer(which_model="base", device=device, use_compile=False)

    # AdamW that restores the previous segment's state and remembers itself for saving.
    opt_path = Path(args.opt_state)
    holder = {}

    class ResumableAdamW(torch.optim.AdamW):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            holder["opt"] = self
            if args.start > 0:
                self.load_state_dict(torch.load(opt_path, map_location="cpu"))
                print(f"[b2_segment] restored AdamW state from {opt_path}", flush=True)

    torch.optim.AdamW = ResumableAdamW

    # Free the MPS cache after each sampled group; keep the last group's stats for sample logs.
    last = {}
    orig_loss = book.compute_grpo_loss_plus_kl

    def loss_fn(**kw):
        stats = orig_loss(**kw)
        last["stats"] = stats
        if torch.backends.mps.is_available():
            torch.mps.empty_cache()
        return stats

    book.compute_grpo_loss_plus_kl = loss_fn

    # Same log-probs as the book's answer_token_logprobs, with every [length, vocab] op on a length
    # padded to a multiple of PAD. The book slices logits to each answer's exact length first, so
    # log_softmax/gather/entropy ran on a new shape for nearly every rollout and MPS kept memory per
    # shape (attempt 2's segment 11-15 was killed twice at 21.7 GB with ~11 GB of real tensors).
    # Padding goes after the sequence and attention is causal, so the real rows are unchanged; the
    # padded rows are dropped before anything is returned.
    pad = int(os.environ.get("RUN_MPS_PAD_TO", "128")) or 128

    def answer_token_logprobs(model, token_ids, prompt_len, return_entropy=False):
        n = token_ids.numel()
        m = -(-n // pad) * pad
        ids = torch.cat([token_ids, token_ids.new_zeros(m - n)])
        logits = model(ids.unsqueeze(0)).squeeze(0).float()  # [m, vocab]
        logprobs = torch.log_softmax(logits, dim=-1)
        targets = torch.cat([ids[1:], ids.new_zeros(1)])  # row i predicts token i + 1
        selected = logprobs.gather(1, targets.unsqueeze(-1)).squeeze(-1)[prompt_len - 1 : n - 1]
        if not return_entropy:
            return selected
        if n - prompt_len <= 0:  # the model emitted EOS at once (book's safeguard)
            return selected, logprobs.new_tensor(0.0)
        step_entropy = -torch.sum(torch.exp(logprobs) * logprobs, dim=-1)  # [m]
        return selected, torch.mean(step_entropy[prompt_len - 1 : n - 1])

    book.answer_token_logprobs = answer_token_logprobs

    # Global step numbers in the logs; sample logs at global multiples of 10.
    orig_samples, orig_metrics = book.append_sample_logs, book.append_step_metrics
    book.append_sample_logs = lambda *a, **k: None

    def metrics_fn(step, steps, *a, **k):
        g = step + args.start
        if g % 10 == 0 and "stats" in last:
            orig_samples(g, last["stats"]["samples"])
        return orig_metrics(g, args.total_steps, *a, **k)

    book.append_step_metrics = metrics_fn

    print(f"[b2_segment] global steps {args.start + 1}..{args.start + args.steps}", flush=True)
    trained = book.train_rlvr_grpo(
        model=model,
        ref_model=None,
        tokenizer=tokenizer,
        math_data=book.load_math_train()[args.start:],
        math500_eval_data=None,
        device=device,
        steps=args.steps,
        num_rollouts=args.num_rollouts,
        max_new_tokens=args.max_new_tokens,
        checkpoint_every=0,
        show_eta=True,
    )

    out = Path(args.out_model)
    torch.save(trained.state_dict(), out.with_suffix(".tmp"))
    os.replace(out.with_suffix(".tmp"), out)
    if opt_path.exists():
        opt_path.unlink()  # disk is tight: never hold two optimizer states
    torch.save(holder["opt"].state_dict(), opt_path)
    print(f"[b2_segment] saved {out} and {opt_path}", flush=True)


if __name__ == "__main__":
    main()

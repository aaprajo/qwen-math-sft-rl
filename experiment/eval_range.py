"""Evaluate a range of MATH-500 problems, exactly as ch03/02_math500-verifier-scripts/evaluate_math500.py does.

The book script only takes the first N problems and cannot resume. Something on this machine kills jobs at
3 hours of wall time (two 500-problem evals died at 10,797 s and 10,819 s), so a long eval is run in chunks.
This script loads the model the same way and calls the same `evaluate_math500_stream` on
`math_data[start:end]`; decoding is greedy, so each record is identical to the one the full run would give
(checked: the first 100 records of a killed 500 run matched the 100 run exactly). Indices in the output are
renumbered to their position in MATH-500 (1-based).

Run from ch03/02_math500-verifier-scripts through experiment/run_mps.py, e.g.
  uv run ../../experiment/run_mps.py ../../experiment/eval_range.py --which_model reasoning \
      --start 195 --end 350 --max_new_tokens 4096 --checkpoint_path <ckpt> --out <jsonl>
"""
import argparse
import json
from pathlib import Path

import torch

from reasoning_from_scratch.ch02 import get_device
from reasoning_from_scratch.ch03 import (
    evaluate_math500_stream,
    load_math500_test,
    load_model_and_tokenizer,
    load_tokenizer_only,
)
from reasoning_from_scratch.qwen3 import QWEN_CONFIG_06_B, Qwen3Model


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--which_model", choices=["base", "reasoning"], default="base")
    p.add_argument("--start", type=int, required=True, help="0-based first problem (inclusive)")
    p.add_argument("--end", type=int, required=True, help="0-based last problem (exclusive)")
    p.add_argument("--max_new_tokens", type=int, default=2048)
    p.add_argument("--checkpoint_path", default=None)
    p.add_argument("--out", required=True)
    args = p.parse_args()

    device = get_device()
    print("Model:", args.which_model)
    print("Device:", device)
    print(f"Problems {args.start}..{args.end - 1} (0-based)")
    math_data = load_math500_test()

    if args.checkpoint_path:
        tokenizer = load_tokenizer_only(which_model=args.which_model)
        model = Qwen3Model(QWEN_CONFIG_06_B)
        model.load_state_dict(torch.load(args.checkpoint_path, map_location="cpu"))
        model.to(device)
    else:
        model, tokenizer = load_model_and_tokenizer(which_model=args.which_model, device=device, use_compile=False)
    model.eval()
    torch.set_float32_matmul_precision("high")

    out = Path(args.out)
    tmp = out.with_suffix(".partial.jsonl")
    evaluate_math500_stream(
        model=model,
        out_path=tmp,
        tokenizer=tokenizer,
        device=device,
        math_data=math_data[args.start:args.end],
        max_new_tokens=args.max_new_tokens,
        verbose=False,
    )
    with tmp.open() as f, out.open("w") as g:
        for line in f:
            r = json.loads(line)
            r["index"] += args.start
            g.write(json.dumps(r, ensure_ascii=False) + "\n")
    tmp.unlink()


if __name__ == "__main__":
    main()

"""Summarize one MATH-500 eval run for experiment/results.md.

Reads the .jsonl written by ch03/02_math500-verifier-scripts/evaluate_math500.py and,
optionally, the console log of the same run captured with `/usr/bin/time -l ... > run.log 2>&1`.

Usage:
    uv run experiment/summarize_eval.py experiment/evals/arm0-base-100.jsonl \
        --which_model base --max_new_tokens 2048 --log experiment/evals/arm0-base-100.log
"""

import argparse
import json
import re
from pathlib import Path

from reasoning_from_scratch.ch03 import load_tokenizer_only

TOKENIZER_DIR = Path(__file__).parent / "qwen3"


def parse_time_log(text):
    """Extract wall time (s) and max RSS (GB) from macOS `/usr/bin/time -l` output."""
    out = {}
    m = re.search(r"([\d.]+)\s+real", text)
    if m:
        out["wall_s"] = float(m.group(1))
    m = re.search(r"(\d+)\s+maximum resident set size", text)
    if m:
        out["max_rss_gb"] = int(m.group(1)) / 1024**3  # macOS reports bytes
    m = re.search(r"Accuracy: ([\d.]+)%", text)
    if m:
        out["script_acc"] = float(m.group(1))
    m = re.search(r"Total time: ([\d.]+) min", text)
    if m:
        out["script_min"] = float(m.group(1))
    m = re.search(r"Average response length: ([\d.]+) tokens", text)
    if m:
        out["script_avg_len"] = float(m.group(1))
    return out


def summarize(jsonl_path, which_model, max_new_tokens):
    tokenizer = load_tokenizer_only(which_model, local_dir=TOKENIZER_DIR)
    rows = [json.loads(line) for line in Path(jsonl_path).read_text(encoding="utf-8").splitlines() if line.strip()]
    lengths = [len(tokenizer.encode(r["generated_text"])) for r in rows]
    n = len(rows)
    return {
        "n": n,
        "acc": 100 * sum(r["correct"] for r in rows) / n,
        "avg_len": sum(lengths) / n,
        "cutoff_pct": 100 * sum(length >= max_new_tokens for length in lengths) / n,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("jsonl")
    parser.add_argument("--which_model", choices=["base", "reasoning"], default="base")
    parser.add_argument("--max_new_tokens", type=int, default=2048)
    parser.add_argument("--log", default=None)
    args = parser.parse_args()

    s = summarize(args.jsonl, args.which_model, args.max_new_tokens)
    if args.log:
        s.update(parse_time_log(Path(args.log).read_text(encoding="utf-8", errors="replace")))

    print(f"Problems:          {s['n']}")
    print(f"Accuracy:          {s['acc']:.1f}%")
    print(f"Avg answer length: {s['avg_len']:.1f} tokens")
    print(f"Cut off at limit:  {s['cutoff_pct']:.1f}% (>= {args.max_new_tokens} tokens)")
    if "wall_s" in s:
        print(f"Wall time:         {s['wall_s'] / 60:.1f} min (whole process, incl. downloads)")
    if "script_min" in s:
        print(f"Eval time:         {s['script_min']:.1f} min (reported by script)")
    if "max_rss_gb" in s:
        print(f"Max RSS:           {s['max_rss_gb']:.2f} GB")
    if "script_acc" in s:
        print(f"Script reported:   {s['script_acc']:.1f}% / {s.get('script_avg_len', float('nan')):.2f} tokens")


if __name__ == "__main__":
    main()

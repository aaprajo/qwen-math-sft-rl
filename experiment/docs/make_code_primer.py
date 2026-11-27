"""Build two PDFs in experiment/docs/:
  code-primer.pdf  every change from the base model to SFT to RL, with code;
  sdd-guide.pdf    how the work was organised with spec-driven development, and a playbook for new features.

Needs reportlab (on the system Python, not a project dependency):
    python3 -I experiment/docs/make_code_primer.py <repo root>
Code excerpts are quoted from the book's code and experiment/ as they are in the repository; "# ..." marks
lines left out.
"""
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    CondPageBreak, KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table,
    TableStyle,
)

ROOT = Path(sys.argv[1])
OUT = ROOT / "experiment/docs/code-primer.pdf"
OUT_SDD = ROOT / "experiment/docs/sdd-guide.pdf"
SUP = "/System/Library/Fonts/Supplemental/"
for name, f in [("Arial", "Arial.ttf"), ("Arial-Bold", "Arial Bold.ttf"), ("Arial-Italic", "Arial Italic.ttf"),
                ("Arial-BoldItalic", "Arial Bold Italic.ttf"), ("Mono", "Courier New.ttf"),
                ("Mono-Bold", "Courier New Bold.ttf")]:
    pdfmetrics.registerFont(TTFont(name, SUP + f))
registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic", boldItalic="Arial-BoldItalic")
registerFontFamily("Mono", normal="Mono", bold="Mono-Bold", italic="Mono", boldItalic="Mono-Bold")

INK = colors.HexColor("#172026")
RUST = colors.HexColor("#A84B14")
BLUE = colors.HexColor("#2B5F96")
GREEN = colors.HexColor("#2E6B3F")
MUTED = colors.HexColor("#5B6770")
PAPER = colors.HexColor("#F5F3EE")
RULE = colors.HexColor("#D9D4CA")

body = ParagraphStyle("body", fontName="Arial", fontSize=10, leading=14.5, textColor=INK, spaceAfter=6)
small = ParagraphStyle("small", parent=body, fontSize=8.5, leading=12, textColor=MUTED)
h1 = ParagraphStyle("h1", parent=body, fontName="Arial-Bold", fontSize=18, leading=22, spaceAfter=8)
part = ParagraphStyle("part", parent=body, fontName="Arial-Bold", fontSize=9, leading=12, textColor=RUST,
                      spaceAfter=2)
h2 = ParagraphStyle("h2", parent=body, fontName="Arial-Bold", fontSize=12, leading=16, spaceBefore=10,
                    spaceAfter=4, textColor=RUST)
title = ParagraphStyle("title", parent=body, fontName="Arial-Bold", fontSize=28, leading=33, spaceAfter=10)
subtitle = ParagraphStyle("subtitle", parent=body, fontSize=13, leading=18, textColor=MUTED)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=14, bulletIndent=3, spaceAfter=3)
code = ParagraphStyle("code", fontName="Mono", fontSize=7.8, leading=10.2, textColor=INK, backColor=PAPER,
                      borderPadding=(6, 6, 6, 6), leftIndent=6, rightIndent=6, spaceBefore=4, spaceAfter=4)
src = ParagraphStyle("src", parent=small, fontSize=7.8, leading=10, spaceAfter=10, leftIndent=6)
cell = ParagraphStyle("cell", parent=body, fontSize=8.6, leading=11.2, spaceAfter=0)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Arial-Bold")
callout = ParagraphStyle("callout", parent=body, backColor=colors.HexColor("#FBEFE6"), borderPadding=(7, 8, 7, 8),
                         leftIndent=8, rightIndent=8, spaceBefore=6, spaceAfter=12)
learn = ParagraphStyle("learn", parent=callout, backColor=colors.HexColor("#E8EFF6"))

S = []
W = A4[0] - 36 * mm


def C(s):
    """Inline code."""
    return f'<font name="Mono" size="9">{escape(s)}</font>'


def P(text, style=body):
    S.append(Paragraph(text, style))


def B(items):
    for t in items:
        S.append(Paragraph(t, bullet, bulletText="•"))


def H(text):
    S.append(CondPageBreak(60 * mm))
    S.append(Paragraph(text, h2))


def chapter(label, text):
    S.append(PageBreak())
    S.append(Paragraph(label, part))
    S.append(Paragraph(text, h1))


def code_block(text, where):
    block = Preformatted(text.strip("\n"), code)
    S.append(KeepTogether([block, Paragraph(escape(where), src)]))


def table(rows, widths, header=True, bold_first_col=False, size=None):
    data = []
    c1, c2 = cell, cellb
    if size:
        c1 = ParagraphStyle("cs", parent=cell, fontSize=size, leading=size * 1.25)
        c2 = ParagraphStyle("csb", parent=c1, fontName="Arial-Bold")
    for i, r in enumerate(rows):
        row = []
        for j, c in enumerate(r):
            st = c2 if (header and i == 0) or (bold_first_col and j == 0) else c1
            row.append(Paragraph(str(c), st))
        data.append(row)
    t = Table(data, colWidths=[w * W for w in widths], repeatRows=1 if header else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
          ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5)]
    if header:
        st += [("BACKGROUND", (0, 0), (-1, 0), PAPER), ("LINEBELOW", (0, 0), (-1, 0), 0.8, INK)]
    t.setStyle(TableStyle(st))
    S.append(t)
    S.append(Spacer(1, 8))


def takeaway(text):
    S.append(Paragraph("<b>What to take from this.</b> " + text, learn))


def pipeline():
    d = Drawing(W, 67 * mm)

    def box(x, y, w, h, label, sub, col):
        d.add(Rect(x, y, w, h, fillColor=colors.white, strokeColor=col, strokeWidth=1.4, rx=4, ry=4))
        d.add(String(x + w / 2, y + h - 13, label, fontName="Arial-Bold", fontSize=9, fillColor=INK,
                     textAnchor="middle"))
        for k, line in enumerate(sub):
            d.add(String(x + w / 2, y + h - 25 - 10 * k, line, fontName="Arial", fontSize=7.2, fillColor=MUTED,
                         textAnchor="middle"))

    def arrow(x1, y1, x2, y2, label=""):
        d.add(Line(x1, y1, x2, y2, strokeColor=MUTED, strokeWidth=1))
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        p = [x2, y2, x2 - 6 * math.cos(a - 0.4), y2 - 6 * math.sin(a - 0.4),
             x2 - 6 * math.cos(a + 0.4), y2 - 6 * math.sin(a + 0.4)]
        d.add(Polygon(p, fillColor=MUTED, strokeColor=MUTED))
        if label:
            d.add(String((x1 + x2) / 2, (y1 + y2) / 2 + 4, label, fontName="Arial", fontSize=7, fillColor=RUST,
                         textAnchor="middle"))

    bw, bh = 108, 52
    box(0, 70, bw, bh, "Arm 0: Base", ["Qwen3 0.6B base", "no training", "18% accuracy (first 100)"], MUTED)
    box(170, 135, bw, bh, "Arm A: SFT", ["distill.py, 1 epoch", "teacher traces", "50% accuracy (first 100)"], BLUE)
    box(170, 70, bw, bh, "Arm B: RL", ["ch06 GRPO, 50 steps", "correctness reward", "46.0% accuracy (500)"], RUST)
    box(170, 5, bw, bh, "Arm B2: modern RL", ["olmo3_style, 50 steps", "active sampling", "43.4% accuracy (500)"], RUST)
    box(345, 135, bw, bh, "Arm C: SFT → RL", ["book script 7_6, 50 steps", "+ format reward", "43.0% accuracy (500)"], RUST)
    arrow(bw, 108, 170, 158, "imitate")
    arrow(bw, 96, 170, 96, "explore")
    arrow(bw, 84, 170, 32, "explore")
    arrow(170 + bw, 161, 345, 161, "explore")
    notes = [("Every arm is scored by the same", "Arial"),
             ("evaluate_math500.py on MATH-500.", "Arial"),
             None,
             ("Percentages are accuracy:", "Arial-Bold"),
             ("the share of problems solved, on", "Arial"),
             ("the first 100 problems or all 500.", "Arial"),
             None,
             ("7_6 is the book's chapter 7 script", "Arial-Bold"),
             ("7_6_plus_format_reward.py: step 6", "Arial"),
             ("of chapter 7, which adds a format", "Arial"),
             ("reward (see Part 5).", "Arial")]
    y = 112
    for n in notes:
        if n:
            d.add(String(345 + bw / 2, y, n[0], fontName=n[1], fontSize=7.4, fillColor=MUTED,
                         textAnchor="middle"))
        y -= 10 if n else 5
    S.append(d)


def footer(text):
    def on_page(canvas, doc):
        canvas.saveState()
        canvas.setFont("Arial", 7.5)
        canvas.setFillColor(MUTED)
        if doc.page > 1:
            canvas.drawString(18 * mm, 10 * mm, text)
            canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"{doc.page}")
        canvas.restoreState()
    return on_page


# ----------------------------------------------------------------------------------------------------------
# Title and how to read
# ----------------------------------------------------------------------------------------------------------
S.append(Spacer(1, 40 * mm))
P("From base to SFT to RL", title)
P("Every change, with the code that makes it: a learning primer for the SFT vs RL vs SFT→RL "
  "experiment on Qwen3 0.6B", subtitle)
S.append(Spacer(1, 6 * mm))
P("<b>Anand Joglekar</b>", ParagraphStyle("author", parent=body, fontSize=13, leading=17, spaceAfter=2))
P("Created with the help of Claude Code · November 2026", small)
S.append(Spacer(1, 8 * mm))
P("This primer walks through what changes at each step of the experiment, from the untrained base model to a "
  "model trained by supervised fine-tuning (SFT), by reinforcement learning (RL), and by both. It covers more "
  "than the code: the data, the tokenizer and prompt, the training objective, every setting that differs from "
  "the book's defaults, how each model is evaluated, and the changes needed to run it all on a 24 GB Mac.")
P("The code is quoted from Sebastian Raschka's <i>Build a Reasoning Model (From Scratch)</i> (the "
  + C("reasoning_from_scratch/") + " package and the chapter scripts) and from this experiment's own "
  + C("experiment/") + " folder. Excerpts are copied from the files; " + C("# ...") + " marks lines left out. Where a caption "
  "says <i>condensed</i>, a few statements are also joined or shortened without changing what they do, and "
  "some comments were added to explain them. "
  "The book's code was never edited: every change in behaviour comes from command-line flags, the choice of "
  "script, or a wrapper in " + C("experiment/") + ".")
S.append(Spacer(1, 6 * mm))
table([
    ["Part", "What it covers"],
    ["1. The map", "All five arms side by side: every setting that changes between them"],
    ["2. The base model", "The model, tokenizer, prompt, greedy decoding and the answer checker"],
    ["3. SFT (Arm A)", "Teacher data, think tokens, building examples, the masked loss, the training loop"],
    ["4. RL with GRPO (Arm B)", "Sampling, the verifiable reward, group advantages, the policy-gradient loss"],
    ["5. SFT → RL (Arm C)", "Starting from the SFT model, the format reward, the clipped objective"],
    ["6. Modern GRPO (Arm B2)", "Active sampling, token-level loss, clip-higher, inner epochs"],
    ["7. Running it on a Mac", "The wrapper, gradient checkpointing, length bucketing, chunks, segments"],
    ["8. Measuring and results", "Cut-off rate, paired tests, the results and what they teach"],
    ["Appendix", "Every command, and a glossary"],
], [0.28, 0.72])
P("Companion documents: " + C("experiment/docs/sdd-guide.pdf") + " shows how the work was planned and "
  "checked with spec-driven development, with a playbook for adding features; "
  + C("experiment/docs/rl-primer.pdf") + " explains the GRPO method in depth; "
  + C("experiment/results.md") + " logs every run; " + C("specs/") + " holds the plan for each phase.", small)

# ----------------------------------------------------------------------------------------------------------
# Part 1: the map
# ----------------------------------------------------------------------------------------------------------
chapter("PART 1", "The map: what changes between the five arms")
P("All five arms start from the same 0.6-billion-parameter Qwen3 base model and are scored on the same "
  "500 competition-math problems (MATH-500). What differs is how, and whether, the model is trained. "
  "SFT changes <i>what the model reads</i>: someone else's worked solutions (<b>imitate</b>). RL changes "
  "<i>who writes the text</i>: the model itself, with a grader deciding which attempts to reinforce "
  "(<b>explore</b>). Almost everything else in the table below, from the tokenizer to the token limits, "
  "follows from those two choices or from the Mac's memory.")
pipeline()
H("Every difference, in one table")
table([
    ["", "0. Base", "A. SFT", "B. RL", "B2. Modern RL", "C. SFT → RL"],
    ["Starts from", "Base weights", "Base weights", "Base weights", "Base weights", "Arm A checkpoint"],
    ["Script", "–", "ch08 distill.py", "ch06 rlvr_grpo_ original_no_kl.py", "ch07 olmo3_style.py",
     "ch07 7_6_plus_ format_reward.py"],
    ["Learns from", "–", "12,000 teacher solutions (5,758 used)", "Its own answers, graded",
     "Its own answers, graded", "Its own answers, graded"],
    ["Uses the answer key?", "–", "No (teacher text)", "Yes, as the reward", "Yes, as the reward",
     "Yes, as the reward"],
    ["Objective", "–", "Cross-entropy on teacher tokens", "Policy gradient, group advantage",
     "Clipped, token-level, no std", "Clipped (ratio stays 1)"],
    ["Reward", "–", "–", "1 if correct", "1 if correct", "correct + 1 if &lt;think&gt; before "
     "&lt;/think&gt;"],
    ["Tokenizer", "base", "reasoning", "base", "base", "reasoning"],
    ["Chat template", "No", "Yes", "No", "No", "Yes"],
    ["Updates", "–", "5,733 (1 per example)", "50 (1 per problem)", "Up to 100 (2 per step)",
     "50 (1 per problem)"],
    ["Answers per update", "–", "1 (teacher's)", "4 sampled", "4 (+ retries)", "4 sampled"],
    ["Learning rate", "–", "1e-5 (default 5e-6)", "1e-5", "1e-5", "1e-5"],
    ["Training tokens per answer", "–", "≤ 2,048 total", "≤ 512 new", "≤ 512 new",
     "≤ 384 new"],
    ["Eval tokens per answer", "2,048", "4,096", "2,048", "2,048", "4,096"],
    ["Train time", "–", "208 min", "25 min", "149 min", "34 min (+ SFT)"],
    ["MATH-500 (* the author's, on all 500)", "15.2%* (18% first 100)", "45.0%* (50% first 100)", "46.0%", "43.4%", "43.0%"],
], [0.17, 0.13, 0.18, 0.17, 0.17, 0.18], bold_first_col=True, size=7.8)
# ----------------------------------------------------------------------------------------------------------
# Part 2: base model
# ----------------------------------------------------------------------------------------------------------
chapter("PART 2 · ARM 0", "The base model: what every arm starts from")
P("Arm 0 changes nothing: it is the reference point. But everything the other arms change is built on "
  "four pieces of base-model code: the network, the tokenizer, the prompt, and the answer checker.")
H("2.1 The network: tokens in, scores for the next token out")
P("Qwen3 0.6B is a stack of 28 transformer blocks. Its " + C("forward") + " turns a sequence of token ids "
  "into <b>logits</b>: for every position, one score per vocabulary entry (151,936 of them) saying how likely "
  "each token is to come next. Training of any kind only changes the weights inside these layers.")
code_block('''
class Qwen3Model(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.tok_emb = nn.Embedding(cfg["vocab_size"], cfg["emb_dim"], dtype=cfg["dtype"])
        self.trf_blocks = nn.ModuleList(
            [TransformerBlock(cfg) for _ in range(cfg["n_layers"])]
        )
        self.final_norm = RMSNorm(cfg["emb_dim"])
        self.out_head = nn.Linear(cfg["emb_dim"], cfg["vocab_size"], bias=False, dtype=cfg["dtype"])
        # ...

    def forward(self, in_idx, cache=None):
        tok_embeds = self.tok_emb(in_idx)
        x = tok_embeds
        # ... causal mask: position i may only look at positions <= i
        for i, block in enumerate(self.trf_blocks):
            blk_cache = cache.get(i) if cache else None
            x, new_blk_cache = block(x, mask, self.cos, self.sin,
                                     start_pos=pos_start, cache=blk_cache)
            if cache is not None:
                cache.update(i, new_blk_cache)
        x = self.final_norm(x)
        logits = self.out_head(x.to(self.cfg["dtype"]))
        return logits
''', "reasoning_from_scratch/qwen3.py: Qwen3Model")
P("Two details matter later. The mask is <b>causal</b>: each position sees only earlier tokens, so adding "
  "tokens at the end never changes the scores of the tokens before them (the Mac memory fix in Part 7 relies "
  "on this). And with a " + C("cache") + ", the model keeps each layer's keys and values, so generating the "
  "next token costs one position, not the whole sequence again.")

H("2.2 Two tokenizers")
P("The book ships two tokenizer files. The <b>base</b> tokenizer encodes text as is and ends answers with "
  + C("<|endoftext|>") + ". The <b>reasoning</b> tokenizer wraps the prompt in Qwen's chat template and ends "
  "answers with " + C("<|im_end|>") + "; its vocabulary already has the " + C("<think>") + " and "
  + C("</think>") + " tokens (ids 151667 and 151668). Arms 0, B and B2 use the base tokenizer; A and C use "
  "the reasoning one, because SFT teaches the model to think inside those tags.")
code_block('''
def _wrap_chat(self, user_msg):
    s = f"<|im_start|>user\\n{user_msg}<|im_end|>\\n"
    if self.add_generation_prompt:
        s += "<|im_start|>assistant"
        if self.add_thinking:
            s += "\\n"  # insert no <think> tag, just a new line
        else:
            s += "\\n<think>\\n\\n</think>\\n\\n"
    return s
''', "reasoning_from_scratch/qwen3.py: Qwen3Tokenizer._wrap_chat (reasoning tokenizer only)")
code_block('''
# Match HF behavior: chat model -> <|im_end|>, base model -> <|endoftext|>
fname = tok_path.name.lower()
if "base" in fname and "reasoning" not in fname:
    self.eos_token = "<|endoftext|>"
else:
    self.eos_token = "<|im_end|>"
''', "reasoning_from_scratch/qwen3.py: Qwen3Tokenizer.__init__")

H("2.3 The prompt")
P("Every arm, in training and in evaluation, sees the same plain prompt. It asks for the final answer in "
  + C("\\boxed{}") + ", which is what the answer checker looks for.")
code_block('''
def render_prompt(prompt):
    template = (
        "You are a helpful math assistant.\\n"
        "Answer the question and write the final result on a new line as:\\n"
        "\\\\boxed{ANSWER}\\n\\n"
        f"Question:\\n{prompt}\\n\\nAnswer:"
    )
    return template
''', "reasoning_from_scratch/ch03.py: render_prompt")

H("2.4 Greedy decoding with a KV cache")
P("For evaluation the model always picks the single most likely next token (" + C("argmax") + "). That makes "
  "evaluation <b>deterministic</b>: the same model gives the same answer every time, which this experiment "
  "later uses to split long evaluations into chunks without changing any result.")
code_block('''
def generate_text_basic_stream_cache(model, token_ids, max_new_tokens, eos_token_id=None):
    model.eval()
    cache = KVCache(n_layers=model.cfg["n_layers"])
    model.reset_kv_cache()

    out = model(token_ids, cache=cache)[:, -1]          # read the whole prompt once
    for step in range(max_new_tokens):
        next_token = torch.argmax(out, dim=-1, keepdim=True)
        if (eos_token_id is not None
                and torch.all(next_token == eos_token_id)):
            break
        yield next_token
        if step + 1 < max_new_tokens:
            out = model(next_token, cache=cache)[:, -1]  # then one token at a time
''', "reasoning_from_scratch/ch02.py: generate_text_basic_stream_cache")
P("An answer that reaches " + C("max_new_tokens") + " before the end token is <b>cut off</b>. Its "
  + C("\\boxed{}") + " answer is usually never written, so it counts as wrong. That is why this experiment "
  "reports the cut-off rate next to accuracy.")

H("2.5 The answer checker")
P("Grading has two steps. First take the content of the <i>last</i> " + C("\\boxed{...}") + " in the "
  "answer, tracking nested braces. Then compare it with the reference answer: as strings first, then as "
  "mathematical expressions with SymPy, so that " + C("1/2") + " and " + C("0.5") + " both count.")
code_block('''
def extract_final_candidate(text, fallback="number_then_full"):
    result = ""
    if text:
        boxed = get_last_boxed(text.strip())        # prefer the last \\boxed{...}
        if boxed:
            result = boxed.strip().strip("$ ")
        elif fallback in ("number_then_full", "number_only"):
            m = RE_NUMBER.findall(text)               # else the last number in the text
            # ...
    return result

def equality_check(expr_gtruth, expr_pred):
    if expr_gtruth == expr_pred:
        return True
    gtruth, pred = sympy_parser(expr_gtruth), sympy_parser(expr_pred)
    if gtruth is not None and pred is not None:
        try:
            return simplify(gtruth - pred) == 0       # equal if the difference simplifies to 0
        except (SympifyError, TypeError):
            pass
    return False
''', "reasoning_from_scratch/ch03.py: extract_final_candidate, equality_check")
P("Note the fallback: in <i>evaluation</i>, an answer with no " + C("\\boxed{}") + " can still be right if "
  "its last number matches. In <i>RL training</i> (Part 4) the fallback is switched off, so only boxed "
  "answers earn a reward.")

H("2.6 The evaluation loop")
code_block('''
for i, row in enumerate(math_data, start=1):
    prompt = render_prompt(row["problem"])    # 1. Apply prompt template
    gen_text = generate_text_stream_concat(   # 2. Generate response
        model, tokenizer, prompt, device,
        max_new_tokens=max_new_tokens,
        verbose=verbose,
    )
    total_len += len(tokenizer.encode(gen_text))
    extracted = extract_final_candidate(gen_text)          # 3. Extract and normalize answer
    is_correct = grade_answer(extracted, row["answer"])    # 4. Grade answer
    num_correct += int(is_correct)
    record = {"index": i, "problem": row["problem"], "gtruth_answer": row["answer"],
              "generated_text": gen_text, "extracted": extracted, "correct": bool(is_correct)}
    f.write(json.dumps(record, ensure_ascii=False) + "\\n")
''', "reasoning_from_scratch/ch03.py: evaluate_math500_stream (lightly condensed)")
P("Every arm is scored by this loop, through the book's " + C("evaluate_math500.py") + ". The per-problem "
  ".jsonl records it writes are what the paired tests in Part 8 compare. Arm 0's settings: "
  + C("--which_model base --max_new_tokens 2048") + ". Result: <b>18% on the first 100 problems</b> (the author "
  "reports 15.2% on all 500), which confirms the pipeline before any training.")
takeaway("The base model already knows a lot of math from pre-training. What it lacks is the habit of "
         "working step by step and ending with a boxed answer. Both SFT and RL are ways of teaching that habit.")

# ----------------------------------------------------------------------------------------------------------
# Part 3: SFT
# ----------------------------------------------------------------------------------------------------------
chapter("PART 3 · ARM A", "SFT: learning by imitating a bigger model")
P("Supervised fine-tuning by distillation trains the small model to reproduce, token by token, worked "
  "solutions written by a much larger <b>teacher</b> model (Qwen3-235B). Nothing is generated during "
  "training: the model only reads.")
table([
    ["What changes from the base model", "How", "Why"],
    ["Training data", "12,000 teacher solutions to MATH training problems", "Something to imitate"],
    ["Answer format", "Teacher's reasoning wrapped in &lt;think&gt;...&lt;/think&gt;, then its write-up",
     "Teaches a separate thinking phase"],
    ["Tokenizer", "Reasoning tokenizer with chat template (" + C("--use_think_tokens") + ")",
     "Knows the think tokens"],
    ["Objective", "Cross-entropy on the answer tokens only", "Learn the answer, not the prompt"],
    ["Settings", "1 epoch, lr 1e-5, gradient clip 1.0, sequences ≤ 2,048", "The run plan (Part 3.6)"],
    ["Evaluation", "Reasoning tokenizer, 4,096 new tokens", "Its answers are much longer"],
], [0.27, 0.46, 0.27])

H("3.1 The teacher data")
P("The author's dataset " + C("rasbt/math_distill") + " has one record per MATH training problem. This "
  "experiment uses the Qwen3-235B partition, " + C("qwen3-235b-a22b-math-train.json") + " (12,000 records, "
  "downloaded once; no API calls). Each record keeps the teacher's private reasoning and its final write-up "
  "separately:")
code_block('''
problem          : 'Evaluate $\\left\\lceil3\\left(6-\\frac12\\right)\\right\\rceil$.'
gtruth_answer    : '17'
message_thinking : "I need to evaluate the expression ... First, let me simplify the expression
                    inside the parentheses: $6 - \\frac{1}{2} = \\frac{12}{2} - ..."
message_content  : 'Evaluate ... First, simplify the expression inside the parentheses: ...'
''', "One record of qwen3-235b-a22b-math-train.json (shortened)")
P("The reference answer " + C("gtruth_answer") + " is <b>not used</b> by SFT: the model learns whatever the "
  "teacher wrote, right or wrong. This is the main contrast with RL, which uses only the answer key.")

H("3.2 Formatting a target answer")
P("With " + C("--use_think_tokens") + ", the teacher's reasoning goes between think tags, followed by its "
  "write-up. Without the flag the two are just concatenated, and the base tokenizer is used.")
code_block('''
def format_distilled_answer(entry, use_think_tokens=False):
    content = str(entry["message_content"]).strip()
    # ...
    content = strip_think_tags(content)
    if "message_thinking" in entry:
        thinking = str(entry["message_thinking"]).strip()
    else:
        thinking = ""
    thinking = strip_think_tags(thinking)

    if use_think_tokens:
        return f"<think>{thinking}</think>\\n\\n{content}"
    if thinking:
        return f"{thinking}\\n\\n{content}"
    return content
''', "ch08/04_train_with_distillation/distill.py: format_distilled_answer")
code_block('''
model, _ = load_model_and_tokenizer(which_model="base", device=device, use_compile=False)
tokenizer_variant = "reasoning" if args.use_think_tokens else "base"
tokenizer = load_tokenizer_only(which_model=tokenizer_variant)
''', "distill.py: main. The weights are always the base model's; only the tokenizer switches.")

H("3.3 Building an example: prompt + answer + end token")
P("Each training example is one token sequence and one number, " + C("prompt_len") + ", that says where the "
  "answer starts. The prompt is encoded with the chat template; the answer is encoded without it.")
code_block('''
prompt = render_prompt(entry["problem"])
prompt_ids = tokenizer.encode(prompt)                                   # chat-wrapped
target_answer = format_distilled_answer(entry)
answer_ids = tokenizer.encode(target_answer, chat_wrapped=False)
token_ids = prompt_ids + answer_ids + [tokenizer.eos_token_id]          # ends with <|im_end|>
examples.append({"token_ids": token_ids, "prompt_len": len(prompt_ids)})
''', "reasoning_from_scratch/ch08.py: build_examples (condensed)")
P("So the model sees: " + C("<|im_start|>user ... Answer:<|im_end|> <|im_start|>assistant") + " then "
  + C("<think> ...reasoning... </think> ...write-up... \\boxed{17} <|im_end|>") + ".")
P("<b>Length filter.</b> " + C("--max_seq_len 2048") + " drops every example longer than 2,048 tokens: only "
  "<b>5,758 of the 12,000</b> fit. That halves the data and removes the hardest, longest solutions, which is "
  "one reason the SFT model still runs long on hard problems. " + C("split_data") + " then shuffles them "
  "(seed 42) and keeps 25 for validation, leaving 5,733 for training.")

H("3.4 The loss: predict the next token, but only in the answer")
P("This is the heart of SFT. The input is the sequence minus its last token; the target is the sequence "
  "shifted by one, so position <i>i</i> is asked to predict token <i>i</i>+1. Slicing from "
  + C("prompt_len - 1") + " keeps only the positions whose target is an answer token: the model is never "
  "trained to reproduce the prompt.")
code_block('''
def compute_example_loss(model, example, device):
    token_ids = example["token_ids"]
    prompt_len = example["prompt_len"]

    input_ids = torch.tensor(token_ids[:-1], dtype=torch.long, device=device).unsqueeze(0)
    target_ids = torch.tensor(token_ids[1:], dtype=torch.long, device=device)

    logits = model(input_ids).squeeze(0)

    answer_start = max(prompt_len - 1, 0)
    answer_logits = logits[answer_start:]
    answer_targets = target_ids[answer_start:]

    loss = torch.nn.functional.cross_entropy(answer_logits, answer_targets)
    return loss
''', "reasoning_from_scratch/ch08.py: compute_example_loss")
P("Cross-entropy here is the average of −log p(teacher's token) over the answer. Driving it down makes "
  "the teacher's exact wording more likely. A validation loss of 0.326 means the model gives the teacher's "
  "next token about e<super>−0.326</super> ≈ 72% probability (a geometric mean over the answer).")

H("3.5 The training loop: one example per update")
code_block('''
optimizer = torch.optim.AdamW(model.parameters(), lr=lr)
model.train()
for epoch in range(1, epochs + 1):
    epoch_examples = list(train_examples)
    rng.shuffle(epoch_examples)
    for example in epoch_examples:
        global_step += 1
        optimizer.zero_grad()
        loss = compute_example_loss(model, example, device)
        loss.backward()
        if grad_clip_norm is not None:
            torch.nn.utils.clip_grad_norm_(model.parameters(), grad_clip_norm)
        optimizer.step()
        if log_every and global_step % log_every == 0:
            val_loss = evaluate_examples(model=model, examples=val_examples, device=device)
            # ... print and append to the CSV
    ckpt_path = save_checkpoint(model=model, checkpoint_dir=checkpoint_dir,
                                step=global_step, suffix=f"epoch{epoch}")
''', "reasoning_from_scratch/ch08.py: train_distillation (condensed)")
P("The batch size is one example: no padding, no batching, the simplest possible loop. It saves a checkpoint "
  "only at the end of each epoch and cannot resume, which shaped how the run was launched (Part 7).")

H("3.6 Settings changed from the book's defaults")
table([
    ["Flag", "Book default", "Used", "Why"],
    [C("--data_path"), "distill_data.json", "qwen3-235b-a22b-math-train.json", "The author's best teacher"],
    [C("--epochs"), "2", "1", "The author's epoch 1 scored best (45.0% vs 43.8%)"],
    [C("--lr"), "5e-6", "1e-5", "The run plan's setting, also used for RL"],
    [C("--grad_clip"), "none", "1.0", "Guards against single-example spikes"],
    [C("--use_think_tokens"), "off", "on", "Separate thinking phase; matches Arm C's script"],
    [C("--max_seq_len"), "2048", "2048", "Unchanged; memory-bound on the Mac"],
    [C("--validation_size"), "25", "25", "Unchanged"],
    [C("--log_every"), "50", "50", "Unchanged: 114 validation passes"],
], [0.26, 0.16, 0.26, 0.32])
P("<b>Result.</b> 5,733 updates in 208 minutes; validation loss 0.451 → 0.326; peak tensor memory 7.3 GB. "
  "Evaluated with " + C("--which_model reasoning --max_new_tokens 4096") + ": <b>50% on the first 100</b> "
  "problems (base: 18%), but answers average 2,008 tokens and <b>34% are cut off</b> at 4,096.")
code_block('''
if args.checkpoint_path:
    # To load the saved RL checkpoint files from chapter 6
    tokenizer = load_tokenizer_only(which_model=which_model)
    model = Qwen3Model(QWEN_CONFIG_06_B)
    state_dict = torch.load(args.checkpoint_path, map_location="cpu")
    model.load_state_dict(state_dict)
    model.to(device)
''', "ch03/02_math500-verifier-scripts/evaluate_math500.py: how every trained checkpoint is evaluated")
takeaway("SFT is ordinary next-token training, applied to answers only. Its power comes entirely from the "
         "data: the small model inherits the teacher's style of reasoning, including its length. Its limit is "
         "the same data: it never sees its own mistakes and never uses the answer key.")

# ----------------------------------------------------------------------------------------------------------
# Part 4: RL (Arm B)
# ----------------------------------------------------------------------------------------------------------
chapter("PART 4 · ARM B", "RL with GRPO: learning from graded attempts")
P("Reinforcement learning with verifiable rewards (RLVR) needs no teacher. For each training problem the "
  "model writes several answers of its own, an automatic checker grades them, and the update makes the "
  "better-than-average answers more likely. Arm B runs the book's simplest version, chapter 6's GRPO "
  "(Group Relative Policy Optimization), from the base model.")
table([
    ["What changes from SFT", "SFT (Arm A)", "GRPO (Arm B)"],
    ["Who writes the training text", "The teacher", "The model itself (sampled)"],
    ["Data used", "Teacher solutions", "Problems and their final answers only"],
    ["Signal", "Every token of the teacher's text", "One number per answer: right or wrong"],
    ["Loss", "−log p(teacher token), averaged", "−advantage × log p(own answer)"],
    ["Updates", "5,733, one per example", "50, one per problem"],
    ["Tokenizer, prompt", "Reasoning, chat template", "Base, plain prompt (as Arm 0)"],
], [0.3, 0.33, 0.37])

H("4.1 The training data: problems and answers")
P("GRPO trains on the MATH training set, " + C("math_train.json") + " (12,000 problems with " + C("problem")
  + ", " + C("level") + ", " + C("type") + ", " + C("solution") + " and " + C("answer") + "). Only "
  + C("problem") + " and " + C("answer") + " are used: the written solution is ignored. Step <i>k</i> uses "
  "problem <i>k</i> in file order, so 50 steps see the first 50 problems once each.")

H("4.2 Sampling answers")
P("Training needs <i>different</i> answers to compare, so sampling replaces greedy decoding: the logits are "
  "divided by a temperature of 0.8, then <b>top-p</b> keeps the smallest set of tokens covering 90% of the "
  "probability, and one token is drawn at random.")
code_block('''
cache = KVCache(n_layers=model.cfg["n_layers"])
model.reset_kv_cache()
logits = model(input_ids.unsqueeze(0), cache=cache)[:, -1]
generated = []
for step in range(max_new_tokens):
    if temperature and temperature != 1.0:
        logits = logits / temperature
    probas = torch.softmax(logits, dim=-1)
    probas = top_p_filter(probas, top_p)
    next_token = torch.multinomial(probas, num_samples=1)
    token_id = next_token.item()
    generated.append(token_id)
    if tokenizer.eos_token_id is not None and token_id == tokenizer.eos_token_id:
        break
    if step + 1 < max_new_tokens:
        logits = model(next_token, cache=cache)[:, -1]
full_token_ids = torch.cat([input_ids, torch.tensor(generated, device=device, dtype=input_ids.dtype)])
return full_token_ids, input_ids.numel(), tokenizer.decode(generated)
''', "ch06/02_rlvr_grpo_scripts_intro/rlvr_grpo_original_no_kl.py: sample_response (condensed)")

H("4.3 The reward: right or wrong, and boxed")
code_block('''
def reward_rlvr(answer_text, ground_truth):
    extracted = extract_final_candidate(
        answer_text, fallback=None  # Require \\boxed{}
    )
    if not extracted:
        return 0.0
    correct = grade_answer(extracted, ground_truth)
    return float(correct)
''', "rlvr_grpo_original_no_kl.py: reward_rlvr")
P("This is the same checker as evaluation (Part 2.5) with one change: " + C("fallback=None") + ". A correct "
  "number without a box earns nothing, so the reward also teaches the answer format.")

H("4.4 Group-relative advantages")
P("Four answers to the same problem form a <b>group</b>. Each answer's <b>advantage</b> is how much better "
  "its reward is than the group's average, divided by the group's spread:")
code_block('''
rewards = torch.tensor(roll_rewards, device=device)
advantages = (rewards - rewards.mean()) / (rewards.std() + 1e-4)
''', "rlvr_grpo_original_no_kl.py: compute_grpo_loss")
table([
    ["Rewards of the 4 answers", "Advantages", "Effect of the update"],
    ["1, 0, 0, 0", "+1.5, −0.5, −0.5, −0.5", "Strongly reinforce the one right answer"],
    ["1, 1, 0, 0", "+0.87, +0.87, −0.87, −0.87", "Push towards the right pair, away from the wrong"],
    ["1, 1, 1, 1 or 0, 0, 0, 0", "0, 0, 0, 0", "Nothing: no answer is better than another"],
], [0.28, 0.34, 0.38])
P("The last row is the catch: a problem that is too easy or too hard teaches nothing. In Arm B, "
  "<b>27 of the 50 steps</b> were like that. Arm B2 (Part 6) exists to fix it.")

H("4.5 How likely was this answer? The sequence log-probability")
P("To push an answer up or down, the loss needs its log-probability under the current model: run the whole "
  "sequence through the model once, take the log-softmax, pick out the log-probability of each token that was "
  "actually generated, and add them up over the answer.")
code_block('''
def sequence_logprob(model, token_ids, prompt_len):
    logits = model(token_ids.unsqueeze(0)).squeeze(0).float()
    logprobs = torch.log_softmax(logits, dim=-1)

    targets = token_ids[1:]
    selected = logprobs[:-1].gather(1, targets.unsqueeze(-1)).squeeze(-1)
    return selected[prompt_len - 1:].sum()
''', "rlvr_grpo_original_no_kl.py: sequence_logprob")
P("Compare it with SFT's loss in Part 3.4: the same shift by one and the same slice from "
  + C("prompt_len - 1") + ". The difference is only <i>whose</i> tokens are scored, the teacher's or the "
  "model's own, and what they are multiplied by.")

H("4.6 The loss")
code_block('''
roll_logps = []
for token_ids, prompt_len in rollout_data:
    logp = sequence_logprob(model, token_ids, prompt_len)
    roll_logps.append(logp)
logps = torch.stack(roll_logps)

pg_loss = -(advantages.detach() * logps).mean()
loss = pg_loss
''', "rlvr_grpo_original_no_kl.py: compute_grpo_loss")
P("Minimising this raises the log-probability of answers with positive advantage and lowers it for "
  "negative ones, in proportion. The advantages are " + C(".detach()") + "ed: they are fixed weights, not "
  "something to optimise. With all advantages zero the loss is zero and the step changes nothing.")
S.append(Paragraph("<b>SFT and GRPO side by side.</b> SFT: loss = −mean log p(teacher's token). "
                   "GRPO: loss = −mean over answers of (advantage × log p(own answer)), the code's "
                   "<font name=\"Mono\">-(advantages * logps).mean()</font>, with each answer's advantage "
                   "from 4.4. If every advantage were +1 "
                   "and the answers were the teacher's, GRPO would be SFT. RL is imitation of your own best "
                   "attempts, weighted by how much better they were.", callout))

H("4.7 The loop and the settings")
code_block('''
optimizer = torch.optim.AdamW(model.parameters(), lr=lr)
for step in range(steps):
    example = math_data[step % len(math_data)]
    stats = compute_grpo_loss(model=model, tokenizer=tokenizer, example=example, device=device,
                              num_rollouts=num_rollouts, max_new_tokens=max_new_tokens,
                              temperature=temperature, top_p=top_p, skip_zero_adv=...)
    if stats["loss_tensor"] is not None:
        optimizer.zero_grad()
        stats["loss_tensor"].backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
''', "rlvr_grpo_original_no_kl.py: train_rlvr_grpo (condensed)")
table([
    ["Flag", "Book default", "Used", "Why"],
    [C("--steps"), "all 12,000", "50", "The run plan; basic GRPO gets unstable past about 50"],
    [C("--num_rollouts"), "8", "4", "Memory: all rollouts' graphs stay alive until backward"],
    [C("--max_new_tokens"), "512", "512", "Largest that fit 24 GB with the Mac fixes"],
    [C("--temperature") + ", " + C("--top_p"), "0.8, 0.9", "0.8, 0.9", "Unchanged"],
    ["lr, clip, seed", "1e-5, 1.0, 42", "1e-5, 1.0, 42", "Unchanged (fixed in the script)"],
], [0.27, 0.16, 0.14, 0.43])
P("<b>Result.</b> 50 steps in 25.3 minutes. The mean reward per 10 steps rose 0.18 → 0.53 → 0.68 "
  "→ 0.80 → 0.60. Evaluated with the base tokenizer at 2,048 tokens: <b>46.0% on all 500</b> "
  "(49% on the first 100), 610 tokens on average, 8.4% cut off.")
takeaway("Fifty graded problems, a single number of feedback per answer, took the base model about as far "
         "as 5,733 teacher solutions did, in an eighth of the time. RL does not teach new mathematics in 50 "
         "steps; it brings out what pre-training already put there, by rewarding the attempts that work.")

# ----------------------------------------------------------------------------------------------------------
# Part 5: SFT -> RL (Arm C)
# ----------------------------------------------------------------------------------------------------------
chapter("PART 5 · ARM C", "SFT → RL: reinforcing a model that already reasons")
P("Arm C runs GRPO on top of Arm A's checkpoint. It uses the chapter 7 script "
  + C("7_6_plus_format_reward.py") + ". Chapter 7 builds GRPO up one numbered script at a time: " + C("7_3") + " adds tracking, "
  + C("7_4") + " the clipped probability ratio, " + C("7_5") + " the KL penalty and " + C("7_6")
  + " a format reward, so " + C("7_6") + " is step 6. Arm C uses it because chapter 6's script loads the base tokenizer, which would not "
  "match a model trained with think tokens and the chat template.")
table([
    ["What changes from Arm B", "Arm B", "Arm C"],
    ["Starting weights", "Base model", C("--checkpoint_path experiment/train/armA-sft-epoch1.pth")],
    ["Tokenizer", "Base", "Reasoning, chat template (to match Arm A)"],
    ["Reward", "Correct (0 or 1)", "Correct + 1.0 × format (0 to 2)"],
    ["Objective", "−advantage × log p", "PPO-style clipped ratio (equal to Arm B's here)"],
    ["Model copies", "One", "Plus an old-model copy per step"],
    ["Rollout length", "512 new tokens", "384 (memory; its answers are longer)"],
    ["Evaluation", "Base, 2,048 tokens", "Reasoning, 4,096 tokens"],
], [0.3, 0.25, 0.45])

H("5.1 Loading the SFT model")
code_block('''
if args.checkpoint_path:
    tokenizer = load_tokenizer_only(which_model="reasoning")
    model = Qwen3Model(QWEN_CONFIG_06_B)
    state_dict = torch.load(args.checkpoint_path, map_location="cpu")
    model.load_state_dict(state_dict)
    model.to(device)
''', "ch07/03_rlvr_grpo_scripts_advanced/7_6_plus_format_reward.py: main")

H("5.2 The format reward")
P("A second reward checks the token ids directly: 1 if the answer contains a " + C("<think>") + " token "
  "before a " + C("</think>") + " token, else 0. It is added to the correctness reward.")
code_block('''
THINK_TOKEN_ID = 151667
END_THINK_TOKEN_ID = 151668

def reward_format(token_ids, prompt_len):
    try:
        gen = token_ids[prompt_len:].tolist()
        return float(gen.index(THINK_TOKEN_ID) < gen.index(END_THINK_TOKEN_ID))
    except ValueError:
        return 0.0

# in compute_grpo_loss_plus_format_reward:
rlvr_reward = reward_rlvr(text, example["answer"])
format_reward = reward_format(token_ids, prompt_len)
if conditional_reward:
    format_reward *= rlvr_reward
reward = rlvr_reward + format_reward_weight * format_reward
''', "7_6_plus_format_reward.py: THINK_TOKEN_ID, reward_format, and the reward in compute_grpo_loss_plus_format_reward (condensed)")
P("With the default " + C("conditional_reward=False") + ", a wrong answer that closes its think tag still "
  "earns 1. An answer cut off before " + C("</think>") + " earns 0 for both parts, so the format reward "
  "indirectly rewards finishing the thinking in time. That pressure on length matters with a 384-token limit: "
  "in steps 1 and 2 every rollout was cut off and every reward was 0.")

H("5.3 The clipped objective, and why it changes nothing here")
P("Chapter 7 adds the PPO-style ratio between the current model and an <b>old</b> copy that generated the "
  "answers, clipped so one update cannot move too far:")
code_block('''
new_logps = torch.stack([sequence_logprob(model, t, p) for t, p in zip(roll_token_ids, roll_prompt_lens)])
old_logps = torch.stack(roll_old_logps).detach()
log_ratio = new_logps - old_logps
ratio = torch.exp(log_ratio)
clipped_ratio = torch.clamp(ratio, 1.0 - clip_eps, 1.0 + clip_eps)

unclipped = ratio * adv
clipped = clipped_ratio * adv
obj = torch.minimum(unclipped, clipped)
pg_loss = -obj.mean()
''', "7_6_plus_format_reward.py: compute_grpo_loss_plus_format_reward (condensed)")
P("The script's default is " + C("--inner_epochs 1") + ": the old copy is made at the start of the step and "
  "the update happens once, so the old and current models are identical when the ratio is computed. The ratio "
  "is exactly 1 (it was logged as 1.00 on all 50 steps), and its gradient is the gradient of log p. The "
  "objective is then mathematically the same as Arm B's. The clip only does something when the same answers "
  "are used for a second update, as in Arm B2. " + C("--kl_coeff") + " defaults to 0, so there is no "
  "reference-model penalty either.")

H("5.4 Settings and result")
table([
    ["Flag", "Book default", "Used", "Why"],
    [C("--checkpoint_path"), "none", "Arm A's epoch-1 checkpoint", "SFT first, then RL"],
    [C("--num_rollouts"), "8", "4", "Same as Arm B"],
    [C("--max_new_tokens"), "512", "384", "4 × 512 was killed for memory in the dry run"],
    [C("--format_reward_weight"), "1.0", "1.0", "Unchanged"],
    [C("--clip_eps") + ", " + C("--inner_epochs"), "10, 1", "10, 1", "Unchanged"],
    [C("--kl_coeff"), "0.0", "0.0", "Unchanged"],
], [0.3, 0.14, 0.24, 0.32])
P("<b>Result.</b> 50 steps in 34.0 minutes. Correctness reward per 10 steps 0.25 → 0.42 → 0.47 "
  "→ 0.62 → 0.47; format reward 0.30 (steps 1–10), 0.70 (31–40) and 0.55 (41–50). Evaluated like Arm A: <b>43.0% on all "
  "500</b> (53% on the first 100). On the first 100, the cut-off rate fell from Arm A's 34% to 13% and the "
  "average answer from 2,008 to 1,285 tokens.")
takeaway("RL on top of SFT kept SFT's accuracy and made its answers shorter and more often finished: the "
         "384-token training limit and the format reward both reward closing the thinking phase early. It did "
         "not add accuracy, perhaps because 50 problems are too few to change what a distilled model knows.")

# ----------------------------------------------------------------------------------------------------------
# Part 6: Modern GRPO (Arm B2)
# ----------------------------------------------------------------------------------------------------------
chapter("PART 6 · ARM B2", "Modern GRPO: the fixes from DAPO, Dr. GRPO and Olmo 3")
P("Arm B wasted 27 of its 50 steps on groups where every answer scored the same. The book's "
  + C("7_7_improvements/olmo3_style.py") + " collects later fixes. Arm B2 runs it with Arm B's settings (base "
  "model, base tokenizer, 4 × 512, 50 steps), so B2 − B isolates the algorithm.")
table([
    ["Change", "What it does", "Paper"],
    ["Zero-gradient filtering + active sampling", "If all 4 rewards are equal, try the next problem, up to 8 "
     "times", "DAPO"],
    ["Token-level loss", "Average over all answer tokens, not over answers", "DAPO"],
    ["No KL penalty", "No reference model", "DAPO, Dr. GRPO"],
    ["Clip-higher", "Clip the ratio to [0.8, 11] instead of [0.8, 1.2]", "DAPO"],
    ["Truncated importance sampling", "Cap the ratio at 11 before clipping", "Yao et al. 2025"],
    ["No std normalization", "Advantage = reward − mean", "Dr. GRPO"],
    ["Two inner epochs", "Two updates per step, each on a fresh group, against a stale old model",
     "PPO, Olmo 3"],
], [0.32, 0.5, 0.18])

H("6.1 Active sampling")
code_block('''
for step in range(steps):
    old_model = copy.deepcopy(model).to(device)
    # ...
    for _ in range(inner_epochs):
        for attempt in range(max_active_sampling_tries):
            example = math_data[(step + attempt) % len(math_data)]
            stats = compute_grpo_loss_plus_kl(model=model, old_model=old_model, example=example, ...)
            if not (active_sampling and stats["zero_grad"]):  # (2) Active sampling (DAPO)
                break
        if stats is None or stats["zero_grad"]:
            continue
        if stats["loss_tensor"] is not None:
            optimizer.zero_grad()
            stats["loss_tensor"].backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
''', "ch07/03_rlvr_grpo_scripts_advanced/7_7_improvements/olmo3_style.py: train_rlvr_grpo (condensed)")
P("Retries draw the <i>next</i> problems in the file, which later steps also use, so B2 sees some problems "
  "more than once. Each step also samples two groups, one per inner epoch. That is the source of both its "
  "benefit (1 dead step out of 50, against 27) and its cost (176 seconds per step, against about 30).")

H("6.2 The loss: token-level, clip-higher, no std")
code_block('''
advantages = rewards - rewards.mean()  # (7) No standard deviation normalization (Dr. GRPO)
zero_grad = rewards.max().item() == rewards.min().item()  # (1) Zero gradient signal filtering (DAPO)
# ...
for idx, (token_ids, prompt_len) in enumerate(zip(roll_token_ids, roll_prompt_lens)):
    new_logp = answer_token_logprobs(model, token_ids, prompt_len)   # (3) one value per token
    log_ratio = new_logp - roll_old_logps[idx]
    ratio = torch.exp(log_ratio)
    ratio = torch.clamp(ratio, max=1.0 + clip_eps_high)              # (6) Truncated importance sampling
    clipped_ratio = torch.clamp(ratio, 1.0 - clip_eps_low, 1.0 + clip_eps_high)  # (5) Clip higher
    token_obj = torch.minimum(ratio * adv[idx], clipped_ratio * adv[idx])
    obj_terms.append(token_obj)
obj = torch.cat(obj_terms).mean()                                    # mean over all tokens
pg_loss = -obj.mean()
''', "olmo3_style.py: compute_grpo_loss_plus_kl (condensed)")
P("Two learning points. <b>Token-level averaging</b> gives a long answer weight in proportion to its length, "
  "where Arm B gives every answer equal weight however long. <b>The ratio is no longer 1</b>: the second inner "
  "epoch updates a model that has already moved, against the old copy, so the clip is live. B2's ratio ranged "
  "0.940 to 1.007.")

H("6.3 Result")
P("Run in 5-step segments for memory reasons (Part 7.6): 149 minutes of training, peak tensor memory "
  "10.8 GB. <b>43.4% on all 500</b> (50% on the first 100), 528 tokens on average, 7.8% cut off. Against "
  "Arm B's 46.0% on the same 500 problems: 175 solved by both, 55 only by B, 42 only by B2; exact McNemar "
  "p = 0.22, so no detectable difference. B2 boxed its answers more often (19 without " + C("\\boxed{}")
  + ", against 45) but did not solve more, and its entropy fell from 0.34 to about 0.1 with no KL penalty.")
takeaway("Fixing the wasted steps did not raise accuracy at this budget. The newer techniques were designed "
         "for long runs with many rollouts per problem; at 50 steps of 4 rollouts, the extra signal mostly "
         "polished the answer format, at six times the training cost.")

# ----------------------------------------------------------------------------------------------------------
# Part 7: Running on a Mac
# ----------------------------------------------------------------------------------------------------------
chapter("PART 7 · ALL ARMS", "Running it on a 24 GB Mac: the changes outside the book")
P("None of the book's files were edited. Every Mac-specific change lives in " + C("experiment/") + " and "
  "either wraps a book script or launches it differently. Each one was checked to give the same numbers.")
table([
    ["Problem", "Change", "Where", "Checked by"],
    ["Peak memory not reported on MPS", "Sample driver and tensor memory in a thread", "run_mps.py",
     "–"],
    ["SFT out of memory (28 layers of attention scores)", "Gradient checkpointing per block",
     "run_mps.py (RUN_MPS_GRAD_CKPT=1)", "test_run_mps.py: same gradients"],
    ["MPS leaks memory per new sequence length", "Pad no-cache passes to multiples of 128",
     "run_mps.py (RUN_MPS_PAD_TO=128)", "test_run_mps.py: same logits"],
    ["Cache fragmentation", "Empty the MPS cache after every optimizer step", "run_mps.py", "–"],
    ["Jobs killed at about 3 hours", "Evaluate in chunks", "eval_range.py, eval_chunks.sh",
     "First 100 records identical"],
    ["B2 swapped the disk full", "5-step segments; padded log-probs", "b2_segment.py",
     "Bit-identical log-probs"],
    ["A closed session killed a run", "Launch detached in its own session", "setsid + caffeinate", "–"],
    ["Eval outputs overwrite each other", "Rename each eval's output", "eval_arm.sh", "–"],
], [0.25, 0.27, 0.26, 0.22])

H("7.1 A wrapper instead of an edit")
P("The pattern behind most fixes: a small launcher patches classes in memory and then runs the book's "
  "script unchanged with " + C("runpy") + ". The patches apply because the script imports the same classes.")
code_block('''
def main():
    script = Path(sys.argv[1]).resolve()
    sys.argv = [str(script)] + sys.argv[2:]
    sys.path.insert(0, str(script.parent))

    if os.environ.get("RUN_MPS_GRAD_CKPT") == "1":
        enable_grad_checkpointing()
    pad_to = int(os.environ.get("RUN_MPS_PAD_TO", "0"))
    if pad_to > 0:
        enable_length_bucketing(pad_to)
    if torch.backends.mps.is_available():
        register_optimizer_step_post_hook(_empty_cache_hook)   # empty the cache after each step
        threading.Thread(target=_sample, daemon=True).start()  # sample peak memory
        atexit.register(_report)

    runpy.run_path(str(script), run_name="__main__")
''', "experiment/run_mps.py: main. Usage: uv run ../../experiment/run_mps.py distill.py --epochs 1 ...")

H("7.2 Gradient checkpointing")
P("The book's attention is written out in full, so for a 2,048-token example every layer keeps a "
  "2,048 × 2,048 score matrix per head for the backward pass. Checkpointing stores only each block's "
  "input and recomputes the block during backward: the same gradients for roughly a third more compute.")
code_block('''
def enable_grad_checkpointing():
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
''', "experiment/run_mps.py: enable_grad_checkpointing")

H("7.3 Length bucketing: an exact fix for a memory leak")
P("On Apple's GPU backend, every new input shape leaves memory behind that " + C("empty_cache()") + " "
  "cannot free: driver memory grew about 0.3 GB per SFT step while the tensors stayed near 6 GB. Padding "
  "each input to a multiple of 128 tokens cuts the number of shapes to 16. Because attention is causal "
  "(Part 2.1), padding at the end leaves the real tokens' logits unchanged, and they are sliced back out.")
code_block('''
def enable_length_bucketing(multiple):
    from reasoning_from_scratch.qwen3 import Qwen3Model
    original_forward = Qwen3Model.forward

    def forward(self, in_idx, cache=None):
        num_tokens = in_idx.shape[1]
        padded = -(-num_tokens // multiple) * multiple          # round up
        if cache is not None or padded == num_tokens:
            return original_forward(self, in_idx, cache=cache)
        pad = in_idx.new_zeros((in_idx.shape[0], padded - num_tokens))
        logits = original_forward(self, torch.cat([in_idx, pad], dim=1), cache=None)
        return logits[:, :num_tokens]

    Qwen3Model.forward = forward
''', "experiment/run_mps.py: enable_length_bucketing")
P("Both patches are tested against the plain model in " + C("experiment/test_run_mps.py") + ". With them, "
  "SFT's peak tensor memory fell to 7.3 GB and the full epoch ran without a crash.")

H("7.4 The 3-hour kill and chunked evaluation")
P("Something on this Mac kills any process at about 3 hours of wall time, even when detached in its own "
  "session: two 500-problem evaluations died at 10,797 and 10,819 seconds. The book's evaluation script "
  "only takes the first <i>N</i> problems and cannot resume, so " + C("eval_range.py") + " loads the model "
  "exactly as it does and calls the same function on a slice. Greedy decoding makes each record identical to "
  "a full run's.")
code_block('''
math_data = load_math500_test()
# ... load the checkpoint exactly as evaluate_math500.py does
evaluate_math500_stream(model=model, out_path=tmp, tokenizer=tokenizer, device=device,
                        math_data=math_data[args.start:args.end],
                        max_new_tokens=args.max_new_tokens, verbose=False)
with tmp.open() as f, out.open("w") as g:
    for line in f:
        r = json.loads(line)
        r["index"] += args.start              # renumber to the position in MATH-500
        g.write(json.dumps(r, ensure_ascii=False) + "\\n")
''', "experiment/eval_range.py (condensed); experiment/eval_chunks.sh runs it per chunk and merges")

H("7.5 Detached, resumable runs")
code_block('''
nohup perl -MPOSIX=setsid -e 'setsid() or die; exec @ARGV' caffeinate -i experiment/phase10_segments.sh \\
    > experiment/train/armB2-phase10.log 2>&1 < /dev/null & disown
''', "The launch pattern: own session (setsid), no sleep (caffeinate), no terminal (nohup, disown)")
P("The first full SFT run died at step 2,500 of 5,733, most likely when its terminal session closed; " + C("distill.py")
  + " saves only at the end of an epoch, so nothing was kept. Every long job since has been launched this way.")

H("7.6 Arm B2 in segments")
P("B2 needs more memory than any other arm: an old-model copy, two groups per step, and many more distinct "
  "lengths. In one process it grew to 26 GB on the 24 GB Mac, swapped until the disk was full, and was killed "
  "at step 25. " + C("b2_segment.py") + " runs the book's own training function 5 steps at a time, each in a "
  "fresh process, and carries the weights and optimizer state across. Three ideas make it exact:")
code_block('''
# 1. Global step k still uses training problem k: the script indexes math_data[step + attempt].
trained = book.train_rlvr_grpo(model=model, ref_model=None, tokenizer=tokenizer,
                               math_data=book.load_math_train()[args.start:], steps=args.steps, ...)

# 2. AdamW's moments carry over between processes.
class ResumableAdamW(torch.optim.AdamW):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        holder["opt"] = self
        if args.start > 0:
            self.load_state_dict(torch.load(opt_path, map_location="cpu"))
torch.optim.AdamW = ResumableAdamW

# 3. The same log-probs, with every [length, vocab] operation on a padded length.
def answer_token_logprobs(model, token_ids, prompt_len, return_entropy=False):
    n = token_ids.numel()
    m = -(-n // pad) * pad
    ids = torch.cat([token_ids, token_ids.new_zeros(m - n)])
    logits = model(ids.unsqueeze(0)).squeeze(0).float()  # [m, vocab]
    logprobs = torch.log_softmax(logits, dim=-1)
    targets = torch.cat([ids[1:], ids.new_zeros(1)])  # row i predicts token i + 1
    selected = logprobs.gather(1, targets.unsqueeze(-1)).squeeze(-1)[prompt_len - 1 : n - 1]
    # ... entropy computed the same way, then sliced
book.answer_token_logprobs = answer_token_logprobs
''', "experiment/b2_segment.py (condensed)")
P("Checks: step 1 of the segmented run reproduced the killed run's step 1 exactly; a two-segment test "
  "restored the optimizer state; and the padded log-probs matched the book's to the bit on six lengths, "
  "including the edge cases of one answer token and none.")
takeaway("Hardware limits forced most of the engineering, but none of it changed the method. The discipline "
         "that kept the results trustworthy: wrap instead of edit, and prove each workaround equivalent before "
         "relying on it.")

# ----------------------------------------------------------------------------------------------------------
# Part 8: Measuring and results
# ----------------------------------------------------------------------------------------------------------
chapter("PART 8", "Measuring the arms, and what the results teach")
H("8.1 What was added to the measurement")
P("The book's script prints accuracy and average length. " + C("experiment/summarize_eval.py") + " reads "
  "the saved .jsonl and also reports the <b>cut-off rate</b>: the share of answers whose token count reaches "
  "the limit. Paired comparisons use the per-problem records: <b>McNemar's test</b> looks only at problems "
  "where two arms disagree and asks whether one side wins them more often than a fair coin would.")
code_block('''
def mcnemar_exact(x, y):
    b = sum(1 for i in x if x[i]["correct"] and not y[i]["correct"])   # only the first arm right
    c = sum(1 for i in x if not x[i]["correct"] and y[i]["correct"])   # only the second arm right
    n, k = b + c, min(b, c)
    return min(1, 2 * sum(math.comb(n, j) for j in range(k + 1)) / 2 ** n)
''', "The paired test used for the comparisons (run inline during Phases 8 and 10)")

H("8.2 The results")
table([
    ["Arm", "All 500", "First 100", "Avg answer", "Cut off", "Train time", "Peak memory"],
    ["0. Base", "15.2%*", "18%", "–", "–", "–", "–"],
    ["A. SFT", "45.0%*", "50%", "2,008 tokens", "34%", "208 min", "7.3 GB"],
    ["B. RL only", "46.0%", "49%", "610 tokens", "8.4%", "25 min", "8.3 GB"],
    ["B2. Modern RL", "43.4%", "50%", "528 tokens", "7.8%", "149 min", "10.8 GB"],
    ["C. SFT → RL", "43.0%", "53%", "1,447 tokens", "16.4%", "208 + 34 min", "9.5 GB"],
], [0.17, 0.12, 0.12, 0.15, 0.1, 0.17, 0.17], bold_first_col=True)
P("* The author's figure; base and Arm A were run on the first 100 here. Token limits: 4,096 for A and C, "
  "2,048 for the others. Arm A's length and cut-off are on the first 100.", small)
table([
    ["Pair", "Problems", "Both right", "Only first", "Only second", "p"],
    ["A vs C", "First 100", "41", "9", "12", "0.66"],
    ["A vs B", "First 100", "39", "11", "10", "1.00"],
    ["B vs C", "All 500", "169", "61", "46", "0.18"],
    ["B vs B2", "All 500", "175", "55", "42", "0.22"],
    ["B2 vs C", "All 500", "163", "54", "52", "0.92"],
], [0.18, 0.16, 0.16, 0.16, 0.18, 0.16], bold_first_col=True)

H("8.3 What the results teach")
B([
    "<b>Both SFT and RL lift the base model by about 30 points</b> (to 45–50% from 15–18%). On this "
    "model and test set, either one is enough to teach step-by-step work ending in a boxed answer.",
    "<b>RL was far cheaper.</b> 50 graded problems in 25 minutes matched 5,733 teacher solutions in 208. "
    "But SFT needed no answer key, and RL needs a reliable automatic grader.",
    "<b>RL on top of SFT added no accuracy, but changed behaviour:</b> cut-offs fell from 34% to 13% on the "
    "first 100 problems. Training at 384 tokens and rewarding a closed think tag both push towards finishing.",
    "<b>Newer GRPO fixes did not help at this budget.</b> Active sampling removed the dead steps, but 50 steps "
    "of 4 rollouts left little room for the extra signal to matter.",
    "<b>No two trained arms differ reliably.</b> Each solves 40–60 problems the other misses, so they "
    "learned somewhat different things, but their totals are within noise (one standard error is about 2.2 "
    "points on 500).",
])
P("Limits: one run and one seed per arm; a very small RL budget; different token limits for the reasoning "
  "and base-tokenizer arms; and the author's numbers standing in for base and Arm A on all 500.", small)

# ----------------------------------------------------------------------------------------------------------
# The SDD guide (a separate PDF): title page, Part 1 spec-driven development, Part 2 playbook
# ----------------------------------------------------------------------------------------------------------
MAIN, S = S, []
S.append(Spacer(1, 40 * mm))
P("Spec-driven development with Claude Code", title)
P("What it brought to a machine-learning experiment, the files it uses, and a playbook for adding "
  "features", subtitle)
S.append(Spacer(1, 6 * mm))
P("<b>Anand Joglekar</b>", ParagraphStyle("author2", parent=body, fontSize=13, leading=17, spaceAfter=2))
P("Created with the help of Claude Code · November 2026", small)
S.append(Spacer(1, 8 * mm))
P("<b>The experiment.</b> The project behind this guide compared ways of teaching a small language model, "
  "Qwen3 0.6B, to solve competition math: supervised fine-tuning on a bigger model's worked solutions (SFT), "
  "reinforcement learning on its own graded answers (RL, with the GRPO algorithm), and both in sequence. "
  "The code came from Sebastian Raschka's <i>Build a Reasoning Model (From Scratch)</i>, which was never "
  "edited, and everything ran on a 24 GB Mac mini over ten roadmap phases and several Claude Code sessions. "
  "Each trained model is called an <b>arm</b>:")
table([
    ["Arm", "How it is trained", "MATH-500 accuracy"],
    ["0. Base", "Not trained: the reference point", "15.2% (book author's run)"],
    ["A. SFT", "Imitates 5,733 worked solutions from a bigger model", "45.0% (book author's run)"],
    ["B. RL", "50 steps of GRPO on its own graded answers", "46.0%"],
    ["B2. Modern RL", "Like B, with newer GRPO fixes", "43.4%"],
    ["C. SFT → RL", "Arm A, then 50 steps of GRPO", "43.0%"],
], [0.2, 0.5, 0.3])
P("<b>This guide</b> is about how the work was organised, not the machine learning. Part 1 says what "
  "spec-driven development (SDD) is and what it brought to the project. Part 2 is a playbook: what to do, and "
  "what to ask Claude Code, to add a new feature or experiment. Part 3 shows the files behind it, with "
  "excerpts from the real ones. The same approach "
  "fits any engineering or data-science project whose work comes in steps that each need a plan, a check "
  "and a record.")
P("Companion document: " + C("experiment/docs/code-primer.pdf") + " walks through every code change from "
  "the base model to SFT to RL, and the changes needed to run it on a Mac.", small)

chapter("PART 1", "Why spec-driven development")
P("Every change in this experiment was planned, made and checked through <b>spec-driven development</b> (SDD): "
  "before any code or run, a short written spec says what a piece of work does, how it will be done and how "
  "to tell it worked. The setup follows DeepLearning.AI's SDD recipe: a constitution written once, a "
  "feature spec for every phase, and a record kept as the work happens.")
table([
    ["Layer", "Files", "Written", "Purpose"],
    ["The constitution", "specs/mission.md, specs/tech-stack.md, specs/roadmap.md, AGENTS.md, the "
     "feature-spec skill", "Once, derived from the repo (commit b6c1bed)", "What the project is for, what "
     "the code does, the phases, and the rules"],
    ["Feature specs", "specs/YYYY-MM-DD-feature/ requirements.md, plan.md, validation.md",
     "Once per phase (9 so far)", "Scope, decisions and checks for one small phase"],
    ["The record", "experiment/results.md, git history", "As work happens", "Every run's command, "
     "settings, outputs and numbers"],
], [0.17, 0.34, 0.2, 0.29])

H("1.1 What SDD brought to this experiment")
P("Each benefit below points to something that actually happened in this project.")
table([
    ["Benefit", "What happened here"],
    ["<b>Gaps found before any run</b>", "Deriving tech-stack.md from the code showed that Arm A's and "
     "Arm C's evals would write the same output file, that peak memory is reported only for CUDA, and that "
     "the scripts' defaults (2 epochs, lr 5e-6, 8 rollouts) differ from the plan. All three were handled "
     "before they could spoil a result."],
    ["<b>Constraints that held</b>", "“Book code is read-only” in mission.md and AGENTS.md is why "
     "every Mac fix became a tested wrapper (code primer, Part 7), and why SFT and base numbers stay comparable with "
     "the author's."],
    ["<b>Done means checked</b>", "Each validation.md names the numbers to expect. Phase 6 set a trigger "
     "(below 40%, evaluate the author's checkpoint); Phase 10 required the policy ratio to differ from 1, "
     "which confirmed the clip was live."],
    ["<b>Every number is traceable</b>", "results.md logs command, settings, outputs and notes for every run, "
     "including the failures, so any figure in either document can be traced to its .jsonl file."],
    ["<b>Memory across sessions</b>", "The work ran over several Claude Code sessions and context resets. "
     "Each session reads the same specs first, so none had to rediscover the plan, and two sessions could "
     "share the long runs without colliding."],
    ["<b>Plans that adapt in writing</b>", "When Phase 10's first run was killed, plan.md and requirements.md "
     "got a dated amendment (segments, why, how it was checked) instead of a silent change."],
    ["<b>Small, reversible steps</b>", "One branch per phase, merged only when its boxes were checked: a "
     "failed attempt never reached main half-done."],
    ["<b>Scope under control</b>", "Ideas such as C2 and the random-reward control went into the roadmap as "
     "“later candidates”, and the decision to skip Arm A's 500-problem eval was recorded there, "
     "with who decided and when."],
], [0.25, 0.75])

takeaway("SDD here is not ceremony: it is a small set of plain text files that an agent and a person both "
         "read before acting. Its value showed most when things went wrong, because the plan, the reason for "
         "each change and the evidence were already written down.")

SDD_FILES_AT = len(S)
chapter("PART 3", "Under the hood: the files SDD created")
P("The playbook in Part 2 works because a few plain text files hold the plan, the rules and the record. "
  "These are excerpts from the real ones in this project.")
H("3.1 The constitution: mission.md")
P("The mission states the question, the audience and the hard constraints. Everything else is checked "
  "against it.")
code_block('''
## Purpose
Answer one question with numbers measured on my own hardware: does GRPO on top of a
distilled (SFT) model beat SFT alone, and by more than GRPO alone beats the base model?
Secondary: does SFT->RL keep SFT's accuracy while shortening answers (fewer cut-off rollouts)?

## Constraints
- **Book code is read-only.** Do not edit `reasoning_from_scratch/`, `ch*/` scripts or notebooks
  (the README says the code mirrors the print book). New work goes in new files.
- **Local Mac only.** Keep each training run at or under ~15 GB (RUN_PLAN memory table).
- **No API spend.** Use the published teacher traces on Hugging Face
  (`rasbt/math_distill`), not `generate_with_openrouter.py`.
- **Author's numbers are the sanity check:** base 15.2%, SFT 45.0% on MATH-500; ...

## What Success Looks Like
- All four arms (0 base, A SFT, B RL, C SFT->RL) trained and evaluated on all 500 MATH-500 problems.
- Every number traceable to a command, checkpoint file and eval `.jsonl` file.
''', "specs/mission.md (excerpt)")

H("3.2 The constitution: tech-stack.md")
P("Derived from the code, not from memory: which script each arm uses, its defaults, where it writes, and "
  "a <b>Gaps</b> list that grew as the runs found new problems.")
code_block('''
| Role | Script | Library | Key defaults |
|---|---|---|---|
| SFT / distillation (Arm A) | `ch08/04_train_with_distillation/distill.py` | `ch08.py` | `--epochs 2`, ...
| GRPO, base tokenizer (Arm B) | `ch06/02_rlvr_grpo_scripts_intro/rlvr_grpo_original_no_kl.py` | ...

## Gaps / Future Considerations
- **Eval output files overwrite each other.** The `.jsonl` name depends only on model kind and
  device, so Arm A and Arm C (both `reasoning` on `mps`) write the same file. Rename or move it after
  each eval.
- **MPS leaks memory per distinct input shape.** Driver memory grows ~0.3 GB per training step when
  sequence lengths vary ... Fix in `experiment/run_mps.py`: `RUN_MPS_PAD_TO=128` ...
- **`distill.py` saves only at the end of an epoch and cannot resume**; a run killed mid-epoch is lost.
''', "specs/tech-stack.md (excerpt)")

S.append(CondPageBreak(105 * mm))  # keep the heading with its long excerpt
H("3.3 The constitution: roadmap.md")
P("Phases small enough for one session, each with a goal, a reason and checkboxes. A phase is done when "
  "every box is checked; results and decisions are written back into it.")
code_block('''
## Phase 10: Modern GRPO from the Base Model (Arm B2)

**Goal:** Test whether the newer GRPO fixes beat the book's basic GRPO (Arm B, 46.0%) at the same
50-step budget, with no new code: the book's `.../7_7_improvements/olmo3_style.py`.

**Why:** 27 of Arm B's 50 steps had all four rollouts score the same and taught nothing. ...

- [x] Read `olmo3_style.py --help` and the code; log the defaults kept and any changed
- [x] Memory and time check: 5 steps at 4x512 with `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128` ...
- [x] `run_mps.py olmo3_style.py --steps 50 ...` (attempt 1 was killed at step 25 ...; attempt 2
      runs in 5-step segments via `experiment/phase10_segments.sh`)
- [x] `experiment/eval_arm.sh armB2-500 base 500 2048 <step 50 checkpoint>` ...
- [x] Add Arm B2 to `experiment/results.md`

**Result:** 43.4% on MATH-500 vs Arm B 46.0% (McNemar p = 0.22): no gain at this budget ...

**Later candidates (not scheduled):** C2 (...); B-random (Arm B with random rewards, ...).
''', "specs/roadmap.md (excerpt)")

H("3.4 The rules for every agent: AGENTS.md")
code_block('''
1. Read `specs/mission.md`, `specs/tech-stack.md` and `specs/roadmap.md`.
2. Work on one roadmap phase per branch (`phase-<N>-<kebab-name>`). Feature specs go in
   `specs/YYYY-MM-DD-<feature>/` (`requirements.md`, `plan.md`, `validation.md`); use the
   `feature-spec` skill in `.claude/skills/feature-spec/` to create them.
3. Do not edit the book code (`reasoning_from_scratch/`, `ch*/`, `tests/`). New code and results go in
   `experiment/`.
4. No new dependencies, cloud GPUs or paid API calls without asking.
5. When a phase is done, check its boxes in `specs/roadmap.md` and commit the phase on its branch.
''', "AGENTS.md (the numbered rules)")

H("3.5 The feature-spec skill")
P("A Claude Code skill in " + C(".claude/skills/feature-spec/SKILL.md") + " turns the next roadmap phase "
  "into a spec the same way every time. Its key steps:")
code_block('''
2. Create branch `phase-<N>-<kebab-name>` from `main`.
3. Before writing anything, ask exactly three questions in one call:
   - **Scope**: what the phase does, produces or measures (commands, output files, data shape).
   - **Decisions**: settings, storage locations, how to handle failures (OOM, slow runs).
   - **Context**: time budget, constraints, open questions.
   Put the answer the specs suggest first in each question.
5. Create `specs/YYYY-MM-DD-<feature-name>/` (today's date) with:
   - `requirements.md`: **Scope** (in / out), **Decisions** (each choice and why), **Context** ...
   - `plan.md`: numbered task groups, each with numbered sub-tasks naming real files and commands
   - `validation.md`: automated checks (real commands, e.g. ...), manual checks (expected numbers,
     files present, numbers logged in `experiment/results.md`), and a definition of done.

After the spec: implement in a fresh session, validate against `validation.md`, check the phase's
boxes in `specs/roadmap.md`, commit on the phase branch, merge, delete the branch.
''', ".claude/skills/feature-spec/SKILL.md (excerpt)")

H("3.6 A feature spec: Phase 10's three files")
P("<b>requirements.md</b> fixes scope and records each decision with its reason, including what the "
  "script changes compared with the previous arm, read from the code:")
code_block('''
## Scope
**In**
- 50 steps of the book's `.../7_7_improvements/olmo3_style.py` from the base model ...
- Evaluate the step-50 checkpoint on all 500 MATH-500 problems (`armB2-500`, base, 2,048 tokens);
  compare with Arm B overall, per problem (McNemar) and by MATH level.
**Out**
- Arms C2 and B-random (later candidates). Phase 9's evals. Editing book code.

## Decisions
- **4 rollouts** (script default 8; 8 does not fit in 24 GB) and **512 tokens** to match Arm B; fall
  back to 384 if the 5-step check runs out of memory or swaps heavily ...
- **All other defaults kept** (clip 0.2/10, 2 inner epochs, no KL, lr 1e-5, seed 42, ...), so B2 is
  "the book's modern recipe" rather than a tuned one.

## Amendment (2026-11-26, after attempt 1)
- **5-step segments, one process each** (`experiment/b2_segment.py`, ...). Attempt 1 ran as one
  process: MPS memory grew from 21 GB to 26 GB by step 8 ...
''', "specs/2026-11-26-modern-grpo/requirements.md (excerpt)")
P("<b>plan.md</b> lists numbered tasks that each name a real command or file; <b>validation.md</b> says how "
  "to know it worked:")
code_block('''
2. 5-step check (from `ch07/03_rlvr_grpo_scripts_advanced/`):
   `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 run_mps.py 7_7_improvements/olmo3_style.py --steps 5 ...`
   -> `experiment/train/armB2-check5-512.*`. Record peak memory, swap, seconds per step; project 50 steps.
4. Analyse: reward per 10 steps; step time and implied retries; zero-gradient steps; B2 vs B on 500
   (overall, McNemar, by level); log in `experiment/results.md`.
5. Close: check the Phase 10 boxes, commit on `phase-10-modern-grpo`, merge, delete the branch.
''', "specs/2026-11-26-modern-grpo/plan.md (excerpt)")
code_block('''
## Manual checks
- Policy ratio differs from 1.00 on some steps (the second inner epoch is off-policy), confirming
  clipping is active, unlike Arm C.
- B2 vs Arm B (46.0%) reported with a paired test; a difference under ~3 points on 500 is noise.

## Definition of done
Arm B2 trained 50 steps, evaluated on 500, compared with Arm B, logged; Phase 10 boxes checked;
committed and merged.
''', "specs/2026-11-26-modern-grpo/validation.md (excerpt)")

H("3.7 The record: results.md and git")
P("The run log has one row per run, failures included, with the same columns every time:")
code_block('''
| Date | Phase / Arm | Command | Settings | Outputs | Notes |
| 2026-11-25 | 7 / Arm B
  | `experiment/eval_arm.sh armB-rl-500 base 500 2048 experiment/train/armB-rl-step50.pth`
  | all 500 | `experiment/evals/armB-rl-500.{jsonl,log}`
  | **46.0% (230/500)**, avg 610 tokens, 8.4% cut off at 2,048; eval 123.1 min;
    peak tensor 1.77 GB. First 100 records identical to `armB-rl-100` ...
''', "experiment/results.md (one run-log row, wrapped)")
code_block('''
17ca2ab Merge Phase 10: modern GRPO (Arm B2)
c28aee3 Phase 10: Arm B2 (olmo3_style GRPO) 43.4% on MATH-500, no gain over Arm B (46.0%, p=0.22)
b58e0b6 Phase 10: shape-bucketed log-probs in b2_segment (exact); resume B2 at step 11
ac337d9 Phase 10: attempt 1 killed at step 25 (memory/swap); rerun in 5-step segments
...
b6c1bed Add SDD constitution derived from existing code
''', "git log --oneline: one branch and one merge per phase, each step committed with its reason")

# ----------------------------------------------------------------------------------------------------------
# SDD guide, Part 2: playbook
# ----------------------------------------------------------------------------------------------------------
SDD_PLAYBOOK_AT = len(S)
chapter("PART 2", "Playbook: adding a new feature or arm")
P("This is what to do, and what to ask Claude Code, to add something new: a new arm such as C2, a new "
  "measurement, or a new analysis. The example throughout is <b>Arm C2</b>: Arm C with a penalty for overlong "
  "answers and a format reward that counts only when the answer is correct. The files each step touches "
  "are shown in Part 3.")
table([
    ["Step", "You do", "Claude Code does", "Files touched"],
    ["1. Add a phase", "Say what you want and why, e.g. “Add a phase to the roadmap for C2”",
     "Writes the phase: goal, why, checkboxes", "specs/roadmap.md"],
    ["2. Spec it", "“Spec phase 11”, then answer three questions: scope, decisions, context",
     "Runs the feature-spec skill: branch, questions, three spec files", "specs/YYYY-MM-DD-…/"],
    ["3. Review", "Read requirements.md: is the scope right, is each decision justified?",
     "Revises on request", "the spec files"],
    ["4. Build", "“Start with phase 11”", "Reads the specs, writes code in experiment/, runs a "
     "small check first", "experiment/*.py, *.sh"],
    ["5. Run", "Nothing, or approve anything outside the folder", "Launches long runs detached; reports "
     "when results land", "experiment/train/, evals/"],
    ["6. Validate", "Check the numbers make sense", "Runs validation.md's checks; logs every run",
     "experiment/results.md"],
    ["7. Close", "–", "Checks the boxes, commits, merges, deletes the branch", "roadmap.md, git"],
    ["8. Learn", "Decide what comes next", "Adds new gaps to tech-stack.md and candidates to the roadmap",
     "specs/tech-stack.md"],
], [0.12, 0.32, 0.34, 0.22])

H("2.1 Step 1: a roadmap entry")
P("A good phase has one goal, a reason grounded in an earlier result, and checkboxes that each name a "
  "command or file. Keep it to one focused session; split anything bigger.")
code_block('''
## Phase 11: SFT -> RL with Length Control (Arm C2)

**Goal:** Test whether penalising overlong answers and rewarding format only on correct answers lets
RL on top of SFT add accuracy (Arm C: 43.0%, 16.4% cut off).

**Why:** Arm C's rollouts mostly hit the 384-token limit, and its format reward paid wrong answers.

- [ ] Write `experiment/c2_reward.py`: wrap `7_6_plus_format_reward.py` with a soft overlong penalty
      (no edits to book code); unit-test the reward on hand-made token sequences
- [ ] 5-step memory and time check at 4x384; keep each process under 2.5 h
- [ ] 50 steps from `experiment/train/armA-sft-epoch1.pth` with `--conditional_reward`
- [ ] `experiment/eval_chunks.sh armC2-500 reasoning 4096 ... - 0 170 340 500`; compare with Arm C
- [ ] Add Arm C2 to `experiment/results.md`
''', "An example entry to add to specs/roadmap.md")

H("2.2 Step 2: answering the three questions well")
table([
    ["Question", "A strong answer for C2"],
    ["Scope", "In: the reward wrapper, 50 steps, a 500-problem eval, a comparison with Arm C. Out: tuning "
     "the penalty, new prompts, more steps."],
    ["Decisions", "Same 4×384 and seed as Arm C, so C2 − C isolates the reward. Penalty starts "
     "at 320 tokens. If memory fails, segments as in Phase 10."],
    ["Context", "About 1.5 h of training and 4 h of eval; the disk has about 14 GB free; the 3-hour kill."],
], [0.2, 0.8])
P("Changing one thing at a time against an existing arm is what makes a result interpretable: C2 keeps "
  "everything from Arm C except the reward.")

H("2.3 The rules to keep")
B([
    "<b>Never edit book code.</b> Wrap it (code primer, Part 7.1) and prove the wrapper is equivalent with a small test.",
    "<b>Check small before running big.</b> A 5-step or 20-problem run first: memory, time per step, "
    "and whether the outputs land where expected.",
    "<b>Assume a 3-hour limit.</b> Split anything longer into chunks or segments.",
    "<b>Log every run, including failures</b>, in results.md: command, settings, outputs, notes.",
    "<b>Write changes of plan into the spec</b> as a dated amendment, with the reason.",
    "<b>Ask first</b> before anything outside the project folder, new dependencies, cloud or API spend, or "
    "pushing to a remote.",
    "<b>Report with a paired test.</b> On 500 problems, a gap under about 4 points is noise.",
])

H("2.4 Prompts that work")
table([
    ["To", "Say"],
    ["Add work", "“Add a phase to the roadmap to carry out the C2 experiment”"],
    ["Start it", "“Start with phase 11” (Claude specs it first if there is no spec yet)"],
    ["Get told", "“Tell me when the C2 500-problem result is ready”"],
    ["Check state", "“Where do we stand now?”"],
    ["Change course", "“Skip the full eval for now” (recorded in the roadmap)"],
    ["Share", "“Update the slides with all this information”"],
], [0.2, 0.8], bold_first_col=True)
takeaway("The playbook is the loop this whole experiment followed for every phase: write down what and why, agree "
         "on how to tell it worked, build and check small, run, record, close. The specs keep that loop "
         "repeatable whoever, or whichever session, does the work.")

# Reading order: Part 1 (why), Part 2 (playbook), then Part 3 (the files)
SDD = S[:SDD_FILES_AT] + S[SDD_PLAYBOOK_AT:] + S[SDD_FILES_AT:SDD_PLAYBOOK_AT]
S = MAIN

# ----------------------------------------------------------------------------------------------------------
# Appendix
# ----------------------------------------------------------------------------------------------------------
chapter("APPENDIX", "Every command, and a glossary")
P("Run from the repository root unless a " + C("cd") + " is shown. Each training command ran with "
  + C("RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128") + " and the detached launch pattern (Part 7.5).")
code_block('''
# Arm 0: base model, first 100 problems (Phase 2, before eval_arm.sh existed)
cd ch03/02_math500-verifier-scripts && uv run evaluate_math500.py --dataset_size 100 --which_model base

# Arm A: SFT, one epoch (from ch08/04_train_with_distillation)
uv run ../../experiment/run_mps.py distill.py --data_path qwen3-235b-a22b-math-train.json \\
    --validation_size 25 --epochs 1 --lr 1e-5 --max_seq_len 2048 --use_think_tokens \\
    --grad_clip 1.0 --log_every 50
experiment/eval_arm.sh armA-sft-100 reasoning 100 4096 experiment/train/armA-sft-epoch1.pth

# Arm B: GRPO from the base model (from ch06/02_rlvr_grpo_scripts_intro)
uv run ../../experiment/run_mps.py rlvr_grpo_original_no_kl.py --steps 50 --num_rollouts 4 \\
    --max_new_tokens 512 --show_eta
experiment/eval_arm.sh armB-rl-500 base 500 2048 experiment/train/armB-rl-step50.pth

# Arm C: GRPO from the SFT model (from ch07/03_rlvr_grpo_scripts_advanced)
uv run ../../experiment/run_mps.py 7_6_plus_format_reward.py --steps 50 --num_rollouts 4 \\
    --max_new_tokens 384 --checkpoint_path ../../experiment/train/armA-sft-epoch1.pth --show_eta
experiment/eval_chunks.sh armC-sft-rl-500 reasoning 4096 experiment/train/armC-sft-rl-step50.pth \\
    experiment/evals/armC-sft-rl-500-killed195.jsonl 195 300 400 500

# Arm B2: modern GRPO in 5-step segments, then 500 problems in two chunks
experiment/phase10_segments.sh
''', "Commands as logged in experiment/results.md (paths shortened where marked by ...)")
H("Glossary")
table([
    ["Term", "Meaning"],
    ["Advantage", "How much better an answer's reward is than its group's average (Part 4.4)"],
    ["Checkpoint", "A saved copy of the model's weights (.pth, about 1.5 GB)"],
    ["Cut off", "An answer that hit the token limit before finishing"],
    ["Distillation", "SFT on a bigger teacher model's outputs"],
    ["Entropy", "How spread out the model's next-token choices are; falling entropy means more confident"],
    ["Epoch", "One pass over the training data"],
    ["GRPO", "Group Relative Policy Optimization: RL that compares several answers to the same problem"],
    ["Greedy decoding", "Always pick the most likely next token; deterministic"],
    ["KV cache", "Saved keys and values so each new token costs one position (Part 2.1)"],
    ["Logits", "The model's raw score for every possible next token"],
    ["Log-probability", "log p of a token or, summed, of a whole answer"],
    ["MPS", "Metal Performance Shaders: PyTorch's backend for Apple GPUs"],
    ["Policy ratio", "p(answer) under the current model divided by under the old copy"],
    ["Rollout", "One sampled answer during RL"],
    ["RLVR", "RL with verifiable rewards: the reward comes from an automatic checker"],
    ["SFT", "Supervised fine-tuning: train on target text with the next-token loss"],
    ["Top-p", "Sample only from the most likely tokens covering probability p"],
], [0.22, 0.78], bold_first_col=True)

doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm,
                        bottomMargin=18 * mm, title="From base to SFT to RL: a code primer",
                        author="Anand Joglekar", creator="Created with the help of Claude Code")
on_page = footer("Code primer · from base to SFT to RL on Qwen3 0.6B")
doc.build(S, onFirstPage=on_page, onLaterPages=on_page)
print(OUT)

doc = SimpleDocTemplate(str(OUT_SDD), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm,
                        bottomMargin=18 * mm, title="Spec-driven development with Claude Code",
                        author="Anand Joglekar", creator="Created with the help of Claude Code")
on_page = footer("Spec-driven development with Claude Code · a guide and playbook")
doc.build(SDD, onFirstPage=on_page, onLaterPages=on_page)
print(OUT_SDD)

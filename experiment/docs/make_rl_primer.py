"""Build experiment/docs/rl-primer.pdf, a primer on the RL (GRPO) method used here. Needs reportlab (not a project dependency): python3 experiment/docs/make_rl_primer.py <repo root>."""
import csv
import sys
from pathlib import Path

from reportlab.graphics.charts.legends import Legend
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.shapes import Drawing, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = Path(sys.argv[1])
OUT = ROOT / "experiment/docs/rl-primer.pdf"
SUP = "/System/Library/Fonts/Supplemental/"
pdfmetrics.registerFont(TTFont("Arial", SUP + "Arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", SUP + "Arial Bold.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Italic", SUP + "Arial Italic.ttf"))
pdfmetrics.registerFont(TTFont("Arial-BoldItalic", SUP + "Arial Bold Italic.ttf"))
pdfmetrics.registerFont(TTFont("Mono", SUP + "Courier New.ttf"))
pdfmetrics.registerFont(TTFont("Mono-Bold", SUP + "Courier New Bold.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily  # noqa: E402
registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic", boldItalic="Arial-BoldItalic")
registerFontFamily("Mono", normal="Mono", bold="Mono-Bold", italic="Mono", boldItalic="Mono-Bold")

INK = colors.HexColor("#172026")
RUST = colors.HexColor("#A84B14")
BLUE = colors.HexColor("#2B5F96")
MUTED = colors.HexColor("#5B6770")
PAPER = colors.HexColor("#F5F3EE")
RULE = colors.HexColor("#D9D4CA")

body = ParagraphStyle("body", fontName="Arial", fontSize=10, leading=14.5, textColor=INK, spaceAfter=6)
small = ParagraphStyle("small", parent=body, fontSize=8.5, leading=12, textColor=MUTED)
h1 = ParagraphStyle("h1", parent=body, fontName="Arial-Bold", fontSize=17, leading=21, spaceBefore=4,
                    spaceAfter=8, textColor=INK)
h2 = ParagraphStyle("h2", parent=body, fontName="Arial-Bold", fontSize=12, leading=16, spaceBefore=10,
                    spaceAfter=4, textColor=RUST)
title = ParagraphStyle("title", parent=body, fontName="Arial-Bold", fontSize=28, leading=33, spaceAfter=10)
subtitle = ParagraphStyle("subtitle", parent=body, fontSize=13, leading=18, textColor=MUTED)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=14, bulletIndent=3, spaceAfter=3)
formula = ParagraphStyle("formula", parent=body, fontSize=11, leading=16, alignment=TA_CENTER,
                         spaceBefore=4, spaceAfter=8, textColor=BLUE)
code = ParagraphStyle("code", fontName="Mono", fontSize=8, leading=10.5, textColor=INK, backColor=PAPER,
                      borderPadding=(6, 6, 6, 6), leftIndent=6, rightIndent=6, spaceBefore=4, spaceAfter=10)
cell = ParagraphStyle("cell", parent=body, fontSize=8.8, leading=11.5, spaceAfter=0)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Arial-Bold")
callout = ParagraphStyle("callout", parent=body, backColor=colors.HexColor("#FBEFE6"), borderPadding=(7, 8, 7, 8),
                         leftIndent=8, rightIndent=8, spaceBefore=6, spaceAfter=12)

S = []


def P(text, style=body):
    S.append(Paragraph(text, style))


def B(items):
    for t in items:
        S.append(Paragraph(t, bullet, bulletText="•"))


def code_block(text):
    S.append(Preformatted(text.strip("\n"), code))


def table(rows, widths, header=True):
    data = [[Paragraph(str(c), cellb if (header and i == 0) else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
          ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    if header:
        st += [("BACKGROUND", (0, 0), (-1, 0), PAPER), ("LINEBELOW", (0, 0), (-1, 0), 0.8, INK)]
    t.setStyle(TableStyle(st))
    S.append(t)
    S.append(Spacer(1, 8))


def read_metrics(path, n=50):
    rows = [r for r in csv.DictReader(open(path)) if r.get("step", "").isdigit()]
    return rows[-n:]


def moving(vals, k=5):
    out = []
    for i in range(len(vals)):
        w = vals[max(0, i - k + 1): i + 1]
        out.append(sum(w) / len(w))
    return out


def reward_chart(series, ymax, ylabel, caption):
    d = Drawing(170 * mm, 62 * mm)
    lp = LinePlot()
    lp.x, lp.y, lp.width, lp.height = 14 * mm, 12 * mm, 120 * mm, 44 * mm
    lp.data = [[(i + 1, v) for i, v in enumerate(vals)] for _, vals, _ in series]
    for i, (_, _, col) in enumerate(series):
        lp.lines[i].strokeColor = col
        lp.lines[i].strokeWidth = 1.6
    lp.xValueAxis.valueMin, lp.xValueAxis.valueMax, lp.xValueAxis.valueStep = 1, 50, 7
    lp.xValueAxis.valueSteps = [1, 10, 20, 30, 40, 50]
    lp.yValueAxis.valueMin, lp.yValueAxis.valueMax = 0, ymax
    lp.yValueAxis.valueStep = ymax / 4
    for ax in (lp.xValueAxis, lp.yValueAxis):
        ax.labels.fontName, ax.labels.fontSize = "Arial", 7
        ax.strokeColor = MUTED
    lp.yValueAxis.gridStrokeColor = RULE
    lp.yValueAxis.visibleGrid = 1
    d.add(lp)
    d.add(String(14 * mm + 60 * mm, 3 * mm, "training step", fontName="Arial", fontSize=7.5, fillColor=MUTED,
                 textAnchor="middle"))
    d.add(String(2 * mm, 58 * mm, ylabel, fontName="Arial", fontSize=7.5, fillColor=MUTED))
    lg = Legend()
    lg.x, lg.y = 138 * mm, 50 * mm
    lg.fontName, lg.fontSize = "Arial", 7.5
    lg.alignment = "right"
    lg.colorNamePairs = [(col, name) for name, _, col in series]
    lg.columnMaximum = 6
    d.add(lg)
    S.append(KeepTogether([d, Paragraph(caption, small)]))
    S.append(Spacer(1, 6))


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Arial", 7.5)
    canvas.setFillColor(MUTED)
    if doc.page > 1:
        canvas.drawString(18 * mm, 10 * mm, "RL primer · SFT vs RL vs SFT→RL on Qwen3 0.6B")
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"{doc.page}")
    canvas.restoreState()


# ------------------------------------------------------------------ data
armB = read_metrics(ROOT / "experiment/train/armB-rl-logs/rlvr_grpo_original_no_kl_metrics.csv")
armC = read_metrics(ROOT / "experiment/train/armC-sft-rl-logs/7_6_plus_format_reward_metrics.csv")
b_rew = [float(r["reward_avg"]) for r in armB]
b_len = [float(r["avg_response_len"]) for r in armB]
c_tot = [float(r["reward_avg"]) for r in armC]
c_fmt = [float(r["format_reward_avg"]) for r in armC]
c_cor = [t - f for t, f in zip(c_tot, c_fmt)]
c_len = [float(r["avg_response_len"]) for r in armC]
b_zero = sum(1 for v in b_rew if v in (0.0, 1.0))
c_cut = sum(1 for v in c_len if v >= 383.5)


def seg_mean(v, a, b):
    return sum(v[a:b]) / (b - a)


# ------------------------------------------------------------------ cover
S.append(Spacer(1, 40 * mm))
P("A primer on the RL method in this experiment", title)
P("Group Relative Policy Optimization (GRPO) with verifiable rewards, as implemented in "
  "<i>Build a Reasoning Model (From Scratch)</i> and run on a 24 GB Mac for Arms B and C", subtitle)
S.append(Spacer(1, 14 * mm))
P("<b>Anand Joglekar</b>", ParagraphStyle("au", parent=body, fontSize=12))
P("Created with the help of Claude Code · 26 November 2026", small)
S.append(Spacer(1, 30 * mm))
P("<b>How to read this.</b> Sections 1–3 explain the idea with no code. Sections 4–6 walk through one "
  "training step exactly as the book's scripts do it, with the formulas and a worked example. Section 7 "
  "covers what Arm C adds. Sections 8–10 cover the memory limits, what the runs actually showed, and the "
  "caveats. Every claim about the method is taken from the code that ran; file and line references are "
  "in section 11.", callout)
S.append(PageBreak())

# ------------------------------------------------------------------ 1
P("1. Where RL fits in this experiment", h1)
P("The research question is whether reinforcement learning (RL) adds anything on top of supervised "
  "fine-tuning (SFT) for a small model doing math. Four arms start from the same Qwen3 0.6B model and are "
  "scored on the same MATH-500 test set:")
table([
    ["Arm", "Training", "What the model learns from"],
    ["0. Base", "none", "–"],
    ["A. SFT", "1 epoch of distillation (5,733 examples, 208 min)",
     "Worked solutions written by a much larger teacher model (Qwen3 235B). The model copies them token by token."],
    ["B. RL only", "50 GRPO steps from the base model (25 min)",
     "Its own attempts. It is told only whether each final answer was right."],
    ["C. SFT → RL", "50 GRPO steps from the Arm A model (34 min)",
     "Its own attempts, scored for correctness and for using the &lt;think&gt;…&lt;/think&gt; format."],
], [28 * mm, 52 * mm, 94 * mm])
P("SFT and RL differ in where the learning signal comes from. SFT needs someone to have written the "
  "answer: the loss is \"how surprised was the model by each token of the teacher's solution\". RL needs only "
  "a way to <i>check</i> an answer. The model writes its own solutions, a checker grades them, and the "
  "model is nudged towards the solutions that scored better than its other attempts. This primer is "
  "about that second mechanism.")

# ------------------------------------------------------------------ 2
P("2. Reinforcement learning for a language model, in one page", h1)
P("Classic RL has an <b>agent</b> that takes <b>actions</b> in an <b>environment</b> and receives "
  "<b>rewards</b>; it learns a <b>policy</b> (a rule for choosing actions) that earns more reward. For a "
  "language model the mapping is direct:")
table([
    ["RL term", "Here"],
    ["Policy π<sub>θ</sub>", "The language model with weights θ. Given the text so far it gives a probability for every next token."],
    ["State", "The prompt (the math problem) plus the tokens generated so far."],
    ["Action", "Choosing the next token (one of about 152,000 vocabulary entries)."],
    ["Episode / rollout", "One complete answer, sampled token by token until the end-of-text token or the length limit."],
    ["Reward", "A single number for the whole answer, given only at the end: 1 if the final answer is correct, else 0."],
    ["Training step", "Sample a few answers to one problem, score them, and update θ."],
], [36 * mm, 138 * mm])
P("The reward arrives only after hundreds of tokens, and it says nothing about <i>which</i> tokens were "
  "good. That is the hard part of RL. The simplest answer, used here, is to credit or blame every token of "
  "an answer equally. Wrong reasoning that happened to reach the right number gets reinforced too; over "
  "many problems the reasoning that <i>reliably</i> reaches right answers wins out.")
P("The policy-gradient idea", h2)
P("Write the probability the model gives to a whole answer <i>y</i> for problem <i>x</i> as "
  "π<sub>θ</sub>(y | x). It is the product of the per-token probabilities, so its logarithm is a sum:")
P("log π<sub>θ</sub>(y | x)  =  Σ<sub>t</sub> log π<sub>θ</sub>(y<sub>t</sub> | x, y<sub>&lt;t</sub>)", formula)
P("The policy-gradient theorem says that to raise expected reward you move θ along "
  "<i>A</i> · ∇<sub>θ</sub> log π<sub>θ</sub>(y | x), where <i>A</i> (the <b>advantage</b>) says how much "
  "better than expected this answer was. A positive advantage makes the whole answer more likely; a negative "
  "one makes it less likely. Everything else in GRPO is about computing a good <i>A</i> cheaply and keeping "
  "the updates stable.")

# ------------------------------------------------------------------ 3
P("3. Verifiable rewards and why GRPO", h1)
P("RLVR: reinforcement learning with verifiable rewards", h2)
P("Chatbot RL (RLHF) needs a learned <i>reward model</i> that guesses how much a human would like an "
  "answer; it can be fooled. Math has a better option: the answer can be checked. The book's reward "
  "function does exactly that:")
code_block('''
def reward_rlvr(answer_text, ground_truth):
    extracted = extract_final_candidate(answer_text, fallback=None)  # require \\boxed{}
    if not extracted:
        return 0.0
    correct = grade_answer(extracted, ground_truth)  # sympy-based equivalence check
    return float(correct)
''')
B(["The answer must appear in <font face='Mono'>\\boxed{...}</font>; an answer with no box scores 0 even if the "
   "number is right. This also teaches the output format the evaluator expects.",
   "<font face='Mono'>grade_answer</font> normalises both sides and uses sympy, so <font face='Mono'>1/2</font>, "
   "<font face='Mono'>0.5</font> and <font face='Mono'>\\frac{1}{2}</font> all match.",
   "It is the same checker the MATH-500 evaluation uses, so training and testing reward the same thing.",
   "The reward is binary: no partial credit for a nearly right derivation."])
P("Why GRPO instead of PPO", h2)
P("The standard algorithm, PPO, estimates the advantage with a second network (a <i>critic</i> or value "
  "model) that predicts the expected reward. For a language model that critic is usually as large as the "
  "policy, which doubles memory. <b>GRPO</b> (Group Relative Policy Optimization, introduced in DeepSeekMath "
  "and used for DeepSeek-R1) drops the critic. It samples a <i>group</i> of answers to the same problem and "
  "uses the group itself as the baseline: an answer's advantage is how its reward compares with its "
  "siblings'. No extra network is needed, which is what makes RL possible at all on one 24 GB Mac.")

# ------------------------------------------------------------------ 4
S.append(PageBreak())
P("4. One GRPO step, exactly as the Arm B script runs it", h1)
P("Arm B runs <font face='Mono'>ch06/02_rlvr_grpo_scripts_intro/rlvr_grpo_original_no_kl.py</font> with "
  "<font face='Mono'>--steps 50 --num_rollouts 4 --max_new_tokens 512</font>. Each step works on one "
  "training problem and has five stages.")
table([
    ["Stage", "What happens", "Setting used"],
    ["1. Pick a problem", "Step <i>k</i> uses problem <i>k</i> of the MATH training set (12,000 problems, the full MATH "
     "dataset minus the 500 test problems), in file order. 50 steps therefore see 50 problems, each once.",
     "<font face='Mono'>math_data[step % len]</font>"],
    ["2. Sample a group", "Generate G = 4 answers to that problem, token by token with a KV cache. Sampling, not "
     "greedy: logits ÷ temperature, then top-p filtering, then a random draw. Stops at end-of-text or the length limit.",
     "G = 4, T = 0.8, top-p 0.9, ≤ 512 new tokens"],
    ["3. Score", "<font face='Mono'>reward_rlvr</font> gives each answer 0 or 1.", "binary"],
    ["4. Advantages", "Normalise the 4 rewards within the group (next section).", "ε = 10<super>−4</super>"],
    ["5. Update", "Recompute each answer's log-probability with gradients on, form the loss, back-propagate, "
     "clip the gradient norm, take one optimiser step.", "AdamW, lr 1×10<super>−5</super>, clip 1.0"],
], [27 * mm, 103 * mm, 44 * mm])
P("The prompt", h2)
P("Every problem is wrapped in the same template (<font face='Mono'>reasoning_from_scratch/ch03.py:render_prompt</font>):")
code_block('''
You are a helpful math assistant.
Answer the question and write the final result on a new line as:
\\boxed{ANSWER}

Question:
<problem text>

Answer:
''')
P("Stage 4: the group-relative advantage", h2)
P("For the G rewards r<sub>1</sub> … r<sub>G</sub> of one group:")
P("A<sub>i</sub>  =  ( r<sub>i</sub> − mean(r) )  /  ( std(r) + 10<super>−4</super> )", formula)
P("(<font face='Mono'>std</font> is PyTorch's default sample standard deviation, dividing by G − 1.) Three "
  "cases cover everything that can happen with binary rewards and G = 4:")
table([
    ["Rewards in the group", "mean", "std", "Advantages", "Effect"],
    ["1, 0, 0, 0 (one right)", "0.25", "0.50", "+1.50, −0.50, −0.50, −0.50",
     "Strong push towards the one correct answer; mild push away from the three wrong ones."],
    ["1, 1, 0, 0 (half right)", "0.50", "0.58", "+0.87, +0.87, −0.87, −0.87", "Symmetric push."],
    ["1, 1, 1, 0 (one wrong)", "0.75", "0.50", "+0.50, +0.50, +0.50, −1.50", "Strong push away from the one wrong answer."],
    ["0, 0, 0, 0 or 1, 1, 1, 1", "0 or 1", "0", "0, 0, 0, 0",
     "<b>No learning signal.</b> The step costs full time but changes nothing (apart from AdamW's momentum)."],
], [36 * mm, 13 * mm, 11 * mm, 44 * mm, 70 * mm])
P("Normalising by the standard deviation makes every informative group contribute a similar-sized update, "
  "whether the problem is easy (3 of 4 right) or hard (1 of 4). The last row matters in practice: a problem "
  "that is far too hard or far too easy for the current model teaches nothing. With only 4 rollouts this "
  f"is common: in Arm B, <b>{b_zero} of the 50 steps</b> had all-equal rewards and gave no signal.")

P("Stage 5: the loss", h2)
P("The log-probability of each sampled answer is recomputed in one full forward pass over prompt + answer "
  "(<font face='Mono'>sequence_logprob</font>): log-softmax over the vocabulary, pick the probability of the "
  "token that was actually generated, sum over the answer tokens only. Then:")
P("L(θ)  =  − (1/G) Σ<sub>i</sub>  A<sub>i</sub> · log π<sub>θ</sub>(y<sub>i</sub> | x)", formula)
code_block('''
rewards    = torch.tensor(roll_rewards)
advantages = (rewards - rewards.mean()) / (rewards.std() + 1e-4)
logps      = torch.stack([sequence_logprob(model, ids, prompt_len) for ids, prompt_len in rollouts])
loss       = -(advantages.detach() * logps).mean()
loss.backward()
torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
optimizer.step()          # AdamW, lr = 1e-5
''')
P("Minimising <i>L</i> raises log π for answers with positive advantage and lowers it for negative ones; "
  "the advantages are <font face='Mono'>detach()</font>ed so they act as fixed weights. The reported "
  "\"loss\" number is therefore not a quality measure the way SFT loss is: it is a weighted sum of "
  "log-probabilities and can be any sign. Watch the <b>reward</b> instead.")

# ------------------------------------------------------------------ 5
P("5. Why this works, and what it quietly does", h1)
B(["<b>It is learning from the model's own best attempts.</b> At temperature 0.8 the same model sometimes "
   "solves a problem and sometimes doesn't. GRPO makes the successful paths more likely and the failed ones "
   "less likely. It cannot teach a skill the model never shows; it <i>sharpens</i> what is already there, "
   "which is why a base model that scores 15% can jump quickly: many of its failures were formatting or "
   "carelessness, not missing knowledge.",
   "<b>Format is learned for free.</b> An unboxed answer always scores 0, so boxing the answer is "
   "rewarded on every problem.",
   "<b>Sequence-level credit.</b> Every token of an answer receives the same advantage. There is no "
   "notion of which step of the reasoning was good.",
   "<b>Length bias.</b> log π is a <i>sum</i> over tokens, so a long answer contributes a larger gradient "
   "than a short one with the same advantage. Long wrong answers get pushed down hard; long right answers get "
   "pushed up hard. Later GRPO variants (Dr. GRPO, DAPO) normalise by length to remove this; the book's script "
   "does not.",
   "<b>On-policy, one update per batch.</b> Fresh answers are sampled every step from the current weights "
   "and used for exactly one optimiser step, then thrown away.",
   "<b>No KL penalty</b> (\"no_kl\" in the file name). Many recipes add a penalty for drifting away from "
   "the starting model. Without it nothing holds the model near its start except the small learning rate "
   "and the short run, which is one reason the book stops at about 50 steps."])

# ------------------------------------------------------------------ 6
P("6. The settings, and why these values", h1)
table([
    ["Setting", "Arm B", "Arm C", "Why"],
    ["Steps", "50", "50", "The book's basic GRPO becomes unstable past ~50 steps (reward collapses); both arms stop there."],
    ["Rollouts per problem G", "4", "4", "RUN_PLAN; the book's default is 8. 8 does not fit in 24 GB; 2 would make the group baseline very noisy."],
    ["Max new tokens", "512", "384", "Memory (section 8). 4 × 512 did not fit for the SFT-started model."],
    ["Temperature / top-p", "0.8 / 0.9", "0.8 / 0.9", "Enough randomness that the 4 answers differ."],
    ["Optimiser", "AdamW 1×10<super>−5</super>", "AdamW 1×10<super>−5</super>", "Script default."],
    ["Gradient clipping", "1.0", "1.0", "Script default; caps a single bad step."],
    ["KL coefficient", "– (none)", "0.0", "Arm C's default; keeps B and C comparable."],
    ["Clip ε", "–", "10.0", "Script default (DeepSeek's value); inactive here, see section 7."],
    ["Format reward weight", "–", "1.0", "Script default."],
    ["Seed", "42", "42", "Script default; one seed per arm."],
    ["Tokenizer / prompt", "base / plain", "reasoning / plain", "Arm C must use the same tokenizer as its SFT start, which knows &lt;think&gt;."],
], [34 * mm, 24 * mm, 24 * mm, 92 * mm])

# ------------------------------------------------------------------ 7
S.append(PageBreak())
P("7. What Arm C adds: format reward, clipping, and a KL option", h1)
P("Arm C runs <font face='Mono'>ch07/03_rlvr_grpo_scripts_advanced/7_6_plus_format_reward.py</font>, the "
  "last of the book's chapter 7 refinements, starting from the Arm A (SFT) checkpoint with "
  "<font face='Mono'>--steps 50 --num_rollouts 4 --max_new_tokens 384</font> and all other defaults.")
P("The format reward", h2)
P("The SFT model learned to reason inside special <font face='Mono'>&lt;think&gt;</font> … "
  "<font face='Mono'>&lt;/think&gt;</font> tokens (token ids 151667 and 151668 in the reasoning tokenizer). "
  "The format reward pays for keeping that structure:")
code_block('''
def reward_format(token_ids, prompt_len):
    gen = token_ids[prompt_len:].tolist()
    return float(gen.index(THINK_TOKEN_ID) < gen.index(END_THINK_TOKEN_ID))  # 0 if missing

reward = reward_rlvr(text, answer) + format_reward_weight * reward_format(token_ids, prompt_len)
''')
P("So each answer now scores 0, 1 or 2: correctness (0/1) plus format (0/1, weight 1.0). The "
  "<font face='Mono'>--conditional_reward</font> option, not used here, would pay the format reward only "
  "for correct answers. With the reward no longer binary, the group advantages get more varied: rewards "
  "2, 1, 1, 0 give advantages +1.22, 0, 0, −1.22, so a correct, well-formatted answer is pushed up and an "
  "unformatted wrong one pushed down even when two answers tie in the middle.")
P("An important interaction: the format reward and the length limit", h2)
P("A <font face='Mono'>&lt;/think&gt;</font> can only be produced if the model finishes reasoning before the "
  "token limit. The SFT model's answers average about 2,000 tokens, but Arm C rollouts stop at 384. Any "
  "rollout that is cut off inside its reasoning gets format 0 <i>and</i> (no boxed answer) correctness 0. "
  "The only way to earn reward is to reason briefly, close the think block and box an answer within 384 "
  "tokens, so this setup pressures the SFT model towards shorter reasoning. Whether that helps or hurts at "
  "evaluation time (where 4,096 tokens are allowed) is one of the things Arm C measures.")
P("The clipped (PPO-style) objective", h2)
P("The chapter 7 script replaces the plain loss with the clipped surrogate objective from PPO. Before the "
  "update it copies the model (\"old model\") and samples with it; the update then uses the probability "
  "ratio between the current and old model:")
P("ρ<sub>i</sub> = exp( log π<sub>θ</sub>(y<sub>i</sub>) − log π<sub>old</sub>(y<sub>i</sub>) ),    "
  "L = − mean<sub>i</sub> min( ρ<sub>i</sub>A<sub>i</sub>,  clip(ρ<sub>i</sub>, 1−ε, 1+ε) A<sub>i</sub> )  +  β · KL", formula)
P("Clipping only matters when the same rollouts are reused for several updates (<font face='Mono'>--inner_epochs</font> "
  "&gt; 1): after the first update the model has moved, ρ drifts from 1, and the clip stops it moving too "
  "far on stale data. <b>In this run <font face='Mono'>inner_epochs</font> = 1</b> (the command-line default), so the "
  "old and current models are identical when the loss is computed, ρ = 1 exactly, and the objective reduces "
  "to Arm B's −mean(A<sub>i</sub> · log π). The logs confirm it: the policy ratio is 1.00 on every one of the 50 "
  "steps. With ε = 10 the clip would be very loose anyway.")
P("The KL option", h2)
P("With <font face='Mono'>--kl_coeff</font> β &gt; 0 the script also keeps a frozen reference copy of the starting "
  "model and adds β · mean(log π<sub>θ</sub> − log π<sub>ref</sub>), a simple estimate of how far the model has "
  "drifted. The default β = 0 was kept, so there is no reference model and no penalty, matching Arm B. "
  "This saves 1.2 GB of memory and keeps B and C comparable, at the cost of nothing restraining drift "
  "beyond the 50-step limit.")
P("Net effect: how B and C actually differ", h2)
table([
    ["", "Arm B", "Arm C"],
    ["Starting model", "Base Qwen3 0.6B", "Arm A (SFT) checkpoint"],
    ["Tokenizer", "base", "reasoning (has &lt;think&gt; tokens)"],
    ["Reward", "correct: 0 or 1", "correct + format: 0, 1 or 2"],
    ["Rollout limit", "512 tokens", "384 tokens"],
    ["Effective loss", "−mean(A · log π)", "the same (ρ = 1, β = 0)"],
    ["Also logged", "reward, length", "+ format reward, entropy, policy ratio, advantage mean/std"],
], [36 * mm, 60 * mm, 78 * mm])

# ------------------------------------------------------------------ 8
P("8. Fitting GRPO into 24 GB on a Mac", h1)
P("Generating the rollouts is cheap: it uses a KV cache and needs no gradients. The expensive part is "
  "stage 5. To back-propagate through log π the scripts keep, for every rollout until "
  "<font face='Mono'>backward()</font>, the float32 logits and log-softmax over the whole vocabulary for every "
  "position, plus the activations of all 28 transformer layers.")
B(["Vocabulary 151,936 × 4 bytes ≈ 0.6 MB per token for the logits, the same again for the log-softmax.",
   "A 600-token prompt + answer is therefore ≈ 0.7 GB per rollout before any layer activations; "
   "4 rollouts ≈ 3 GB, and the attention activations grow with the square of the length.",
   "On Apple's MPS backend this measured about twice the repository's CUDA figures: 4 × 512 at first "
   "ran out of memory at 22.8 GB of tensors."])
P("Two fixes, both in <font face='Mono'>experiment/run_mps.py</font> so the book's code stays unchanged, "
  "made 4 × 512 fit for Arm B:")
B(["<b>Gradient checkpointing</b> (<font face='Mono'>RUN_MPS_GRAD_CKPT=1</font>): store only each block's input "
   "and recompute the block during backward. Same gradients, roughly a third more compute.",
   "<b>Length bucketing</b> (<font face='Mono'>RUN_MPS_PAD_TO=128</font>): pad no-cache forward passes to a "
   "multiple of 128 tokens. MPS leaks memory for every distinct tensor shape; 16 buckets instead of "
   "hundreds of lengths stops the growth. Causal attention means the padding cannot change any real token's "
   "logits (tested in <font face='Mono'>experiment/test_run_mps.py</font>)."])
P("Measured peaks: Arm B 4 × 512 used 8.3 GB of tensors and 23.6 GB of driver memory. Arm C needs more, "
  "because it also holds the \"old model\" copy and its sampled answers run to the limit far more often; "
  "4 × 512 pushed the Mac into 14 GB of swap and the process was killed, so Arm C uses 4 × 384 "
  "(9.5 GB tensors, 22.5 GB driver).")

# ------------------------------------------------------------------ 9
S.append(PageBreak())
P("9. What the runs showed", h1)
P("Arm B: RL from the base model", h2)
reward_chart([("reward per step", b_rew, colors.HexColor("#C9B9A6")),
              ("5-step moving average", moving(b_rew), RUST)], 1.0, "mean reward (0–1)",
             "Arm B training reward (fraction of the 4 rollouts that were correct) per step, 25.3 minutes in total.")
table([
    ["Steps", "1–10", "11–20", "21–30", "31–40", "41–50"],
    ["Mean reward"] + [f"{seg_mean(b_rew, a, a + 10):.2f}" for a in range(0, 50, 10)],
    ["Mean answer length (tokens)"] + [f"{seg_mean(b_len, a, a + 10):.0f}" for a in range(0, 50, 10)],
], [50 * mm] + [24.8 * mm] * 5)
P("The reward rises from under 0.2 to 0.8 within 40 steps, then dips, the start of the instability the "
  "book warns about. Answers stay short (250–350 tokens). Each step sees a new problem, so the curve is "
  "noisy: it mixes learning with the difficulty of whichever problem came up.")
P("Arm C: RL from the SFT model", h2)
reward_chart([("correctness (5-step avg)", moving(c_cor), RUST),
              ("format (5-step avg)", moving(c_fmt), BLUE),
              ("total (5-step avg)", moving(c_tot), INK)], 2.0, "mean reward",
             "Arm C training reward per step, 5-step moving averages. Total = correctness + format (0–2). 34 minutes in total.")
table([
    ["Steps", "1–10", "11–20", "21–30", "31–40", "41–50"],
    ["Correctness"] + [f"{seg_mean(c_cor, a, a + 10):.2f}" for a in range(0, 50, 10)],
    ["Format"] + [f"{seg_mean(c_fmt, a, a + 10):.2f}" for a in range(0, 50, 10)],
    ["Mean rollout length (tokens, limit 384)"] + [f"{seg_mean(c_len, a, a + 10):.0f}" for a in range(0, 50, 10)],
], [50 * mm] + [24.8 * mm] * 5)
P(f"The first two steps scored zero: every rollout ran to the 384-token limit. Rollouts stay close to the "
  f"limit throughout (mean 360–380 tokens; {c_cut} of 50 steps averaged the full 384), so most answers were "
  "still being cut off, but enough finished in time for both rewards to rise. Correctness more than doubled "
  "(0.25 to 0.62) from the first to the fourth block of 10 steps.")
P("MATH-500 results so far", h2)
table([
    ["Arm", "First 100 problems", "All 500", "Avg answer length", "Cut off at limit"],
    ["0. Base", "18.0%", "15.2% (author)", "87 tokens", "1%"],
    ["A. SFT", "50.0%", "Phase 9 (author: 45.0%)", "2,008 tokens", "34% (at 4,096)"],
    ["B. RL only", "49.0%", "46.0%", "610 tokens", "8.4% (at 2,048)"],
    ["C. SFT → RL", "53.0%", "43.0%", "1,447 tokens", "16.4% (at 4,096)"],
], [30 * mm, 32 * mm, 42 * mm, 34 * mm, 36 * mm])
P("Evaluation is greedy (no sampling), so it is deterministic: rerunning gives identical answers. "
  "Fifty GRPO steps from the base model, with no teacher data and 25 minutes of training, match a "
  "208-minute SFT run on the first 100 problems while writing answers about a quarter as long.")
P("Adding 50 RL steps on top of SFT (Arm C) moved the first 100 problems from 50% to 53%, within the "
  "±5-point noise, but it changed <i>how</i> the model answers much more clearly: average length fell from "
  "2,008 to 1,285 tokens and answers cut off at the 4,096-token limit fell from 34% to 13%. That is the "
  "384-token training cap from section 7 at work: RL taught the SFT model to finish its reasoning sooner. "
  "Per problem, A and C both solved 41; 9 were solved only by A and 12 only by C, so RL reshuffled which "
  "problems succeed as well as adding a few. Across A, B and C, 67 of the 100 problems were solved by at "
  "least one arm.")
P("The first 100 problems flattered Arm C. On all 500 it scored <b>43.0%</b>, against 46.0% for RL alone: "
  "53% on problems 1–100 but 40.5% on 101–500. The 3-point gap to Arm B is not significant (of the problems "
  "only one arm solved, B solved 61 and C 46; McNemar p ≈ 0.15). By difficulty level C matches B on the easiest "
  "and hardest problems and trails on the middle levels (level 3: 49% vs 60%). 16% of C's answers still run past "
  "4,096 tokens and count as wrong. Whether RL helped the SFT model at all needs Arm A's own 500-problem score "
  "(Phase 9; the author reports 45.0%).")

# ------------------------------------------------------------------ 10
P("10. Caveats and limits", h1)
B(["<b>Sampling noise in the scores.</b> One standard error is about ±5 points on 100 problems and about "
   "±2.2 on 500. A 1-point gap between A and B on 100 problems is not a difference.",
   "<b>One seed per arm.</b> RL runs vary from seed to seed; with 50 steps, which 50 problems came first matters.",
   "<b>50 problems seen.</b> RL here trains on 50 of 12,000 training problems, once each. The large gain "
   "says more about what the base model could already do than about RL learning new math.",
   "<b>Training reward is not test accuracy.</b> Training uses sampled answers on training problems; tests "
   "use greedy answers on unseen problems with a larger length limit.",
   "<b>No KL, no length normalisation,</b> plain sequence-level credit: these are the book's "
   "\"original\" GRPO choices, not the strongest current recipe.",
   "<b>Arm C's 384-token limit</b> is a hardware compromise. It pressures the model towards short "
   "reasoning that its SFT training did not produce, so Arm C's result partly measures that mismatch.",
   "<b>Memory fixes change speed, not maths.</b> Checkpointing and padding are tested to give the same "
   "gradients and logits; they are not a source of differences."])

# ------------------------------------------------------------------ 11
P("11. Where it is in the code", h1)
table([
    ["Piece", "File and line"],
    ["Prompt template", "reasoning_from_scratch/ch03.py:413 (render_prompt)"],
    ["Training data (MATH minus MATH-500)", "reasoning_from_scratch/ch06.py:19 (load_math_train)"],
    ["Sampling a rollout", "ch06/02_rlvr_grpo_scripts_intro/rlvr_grpo_original_no_kl.py:36 (sample_response)"],
    ["Correctness reward", "…/rlvr_grpo_original_no_kl.py:94 (reward_rlvr)"],
    ["Answer log-probability", "…/rlvr_grpo_original_no_kl.py:85 (sequence_logprob)"],
    ["GRPO loss, Arm B", "…/rlvr_grpo_original_no_kl.py:104 (compute_grpo_loss)"],
    ["Training loop, Arm B", "…/rlvr_grpo_original_no_kl.py:250 (train_rlvr_grpo)"],
    ["Format reward", "ch07/03_rlvr_grpo_scripts_advanced/7_6_plus_format_reward.py:142 (reward_format)"],
    ["Clipped loss + KL, Arm C", "…/7_6_plus_format_reward.py:150 (compute_grpo_loss_plus_format_reward)"],
    ["Training loop, Arm C (old-model copy, inner epochs)", "…/7_6_plus_format_reward.py:363 (train_rlvr_grpo)"],
    ["MPS memory fixes", "experiment/run_mps.py; tests in experiment/test_run_mps.py"],
    ["Run scripts", "experiment/phase7.sh (Arm B), experiment/phase8.sh (Arm C)"],
    ["Logged numbers", "experiment/results.md"],
], [62 * mm, 112 * mm])

P("12. Glossary", h1)
table([
    ["Term", "Meaning"],
    ["Advantage A", "How much better an answer scored than its group's average, in units of the group's standard deviation."],
    ["Clipping (ε)", "PPO's cap on how far one update can change an answer's probability when rollouts are reused."],
    ["Format reward", "+1 if the answer has &lt;think&gt; before &lt;/think&gt;; Arm C only."],
    ["GRPO", "Group Relative Policy Optimization: policy gradient with a group-mean baseline and no critic."],
    ["Greedy decoding", "Always take the most likely next token; used for evaluation, so results are deterministic."],
    ["KL penalty (β)", "A cost for drifting from a frozen reference model; 0 in both arms here."],
    ["Policy", "The model viewed as a rule for choosing the next token."],
    ["Rollout", "One complete sampled answer to a training problem."],
    ["RLVR", "RL with verifiable rewards: the reward is computed by checking the answer, not by a learned model."],
    ["Top-p", "Sample only from the smallest set of tokens whose probabilities add up to p (0.9)."],
], [32 * mm, 142 * mm])
P("Further reading: Shao et al., <i>DeepSeekMath</i> (2024), which introduced GRPO; DeepSeek-AI, "
  "<i>DeepSeek-R1</i> (2025), RLVR at scale with a format reward; Schulman et al., <i>Proximal Policy "
  "Optimization</i> (2017); Raschka, <i>Build a Reasoning Model (From Scratch)</i>, chapters 6 and 7.", small)

OUT.parent.mkdir(parents=True, exist_ok=True)
doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm,
                        bottomMargin=18 * mm, title="A primer on the RL method in this experiment",
                        author="Anand Joglekar", subject="GRPO with verifiable rewards, Arms B and C")
doc.build(S, onFirstPage=on_page, onLaterPages=on_page)
print(OUT)

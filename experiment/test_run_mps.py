"""Gradient checkpointing in experiment/run_mps.py must not change the loss or gradients.

Run: uv run pytest experiment/test_run_mps.py
"""

import copy
import importlib.util
from pathlib import Path

import torch

from reasoning_from_scratch.qwen3 import QWEN_CONFIG_06_B, Qwen3Model, TransformerBlock


def _load_run_mps():
    spec = importlib.util.spec_from_file_location("run_mps", Path(__file__).parent / "run_mps.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _loss_and_grads(model, ids):
    model.zero_grad()
    logits = model(ids).float()
    loss = torch.nn.functional.cross_entropy(logits[0, :-1], ids[0, 1:])
    loss.backward()
    return loss.item(), [p.grad.clone() for p in model.parameters()]


def test_checkpointing_matches_plain_forward():
    torch.manual_seed(0)
    cfg = dict(QWEN_CONFIG_06_B, n_layers=2, emb_dim=64, hidden_dim=128, n_heads=4,
               n_kv_groups=2, head_dim=16, vocab_size=101, context_length=64,
               dtype=torch.float32)
    model = Qwen3Model(cfg)
    ids = torch.randint(0, cfg["vocab_size"], (1, 32))

    reference = copy.deepcopy(model)
    original_forward = TransformerBlock.forward
    try:
        loss_ref, grads_ref = _loss_and_grads(reference, ids)
        _load_run_mps().enable_grad_checkpointing()
        assert TransformerBlock.forward is not original_forward
        loss_ckpt, grads_ckpt = _loss_and_grads(model, ids)
    finally:
        TransformerBlock.forward = original_forward

    assert abs(loss_ref - loss_ckpt) < 1e-6
    for g_ref, g_ckpt in zip(grads_ref, grads_ckpt):
        torch.testing.assert_close(g_ref, g_ckpt)


def test_length_bucketing_matches_plain_forward():
    torch.manual_seed(0)
    cfg = dict(QWEN_CONFIG_06_B, n_layers=2, emb_dim=64, hidden_dim=128, n_heads=4,
               n_kv_groups=2, head_dim=16, vocab_size=101, context_length=64,
               dtype=torch.float32)
    model = Qwen3Model(cfg)
    ids = torch.randint(0, cfg["vocab_size"], (1, 21))

    reference = copy.deepcopy(model)
    original_forward = Qwen3Model.forward
    try:
        loss_ref, grads_ref = _loss_and_grads(reference, ids)
        logits_ref = reference(ids)
        _load_run_mps().enable_length_bucketing(16)
        logits_pad = model(ids)
        loss_pad, grads_pad = _loss_and_grads(model, ids)
    finally:
        Qwen3Model.forward = original_forward

    assert logits_pad.shape == logits_ref.shape
    torch.testing.assert_close(logits_pad, logits_ref, rtol=1e-5, atol=1e-5)
    assert abs(loss_ref - loss_pad) < 1e-5
    for g_ref, g_pad in zip(grads_ref, grads_pad):
        torch.testing.assert_close(g_ref, g_pad, rtol=1e-4, atol=1e-6)

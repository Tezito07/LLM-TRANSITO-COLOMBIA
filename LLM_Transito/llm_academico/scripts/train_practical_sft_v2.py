"""Ajuste supervisado v2 desde el checkpoint base; conserva intactos los pesos v1."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import torch
from safetensors.torch import load_model
from torch.utils.data import DataLoader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.config import GPTConfig
from src.model.transformer import GPT
from src.sft.checkpointing import save
from src.sft.dataset import SFTDataset


def evaluate(model: GPT, loader: DataLoader, device: torch.device) -> float:
    model.eval(); values = []
    with torch.no_grad():
        for inputs, targets in loader:
            _, loss = model(inputs.to(device), targets.to(device)); values.append(float(loss))
    return sum(values) / len(values)


def main() -> None:
    config = json.loads((ROOT / "configs" / "sft_practical_v2.json").read_text(encoding="utf-8"))
    torch.manual_seed(config["seed"])
    device = torch.device("cuda" if config["device"] == "auto" and torch.cuda.is_available() else "cpu")
    architecture = GPTConfig.from_artifacts(ROOT / "data" / "tokenizer" / "tokenizer_config.json")
    model = GPT(architecture).to(device)
    load_model(model, str(ROOT / "checkpoints" / "pretrain_13m" / "step_001000" / "model.safetensors"))
    train = DataLoader(SFTDataset(ROOT / "data" / "sft_v2" / "processed" / "train_sft_v2.h5"), batch_size=config["batch_size"], shuffle=True)
    valid = DataLoader(SFTDataset(ROOT / "data" / "sft_v2" / "processed" / "valid_sft_v2.h5"), batch_size=config["batch_size"])
    optimizer = torch.optim.AdamW(model.parameters(), lr=config["learning_rate"], weight_decay=config["weight_decay"])
    best, step, rows = float("inf"), 0, []
    optimizer.zero_grad(set_to_none=True)
    for epoch in range(1, config["max_epochs"] + 1):
        model.train(); losses = []
        for inputs, targets in train:
            _, loss = model(inputs.to(device), targets.to(device))
            (loss / config["gradient_accumulation_steps"]).backward()
            if (step + 1) % config["gradient_accumulation_steps"] == 0:
                grad_norm = float(torch.nn.utils.clip_grad_norm_(model.parameters(), config["grad_clip"]))
                optimizer.step(); optimizer.zero_grad(set_to_none=True)
            step += 1; losses.append(float(loss.detach()))
        train_loss, valid_loss = sum(losses) / len(losses), evaluate(model, valid, device)
        metrics = {"epoch": epoch, "global_step": step, "train_loss": train_loss, "valid_loss": valid_loss,
                   "train_perplexity": math.exp(min(train_loss, 20)), "valid_perplexity": math.exp(min(valid_loss, 20)),
                   "learning_rate": optimizer.param_groups[0]["lr"], "device": str(device)}
        rows.append(metrics)
        destination = ROOT / "checkpoints" / "sft_practical_v2" / f"epoch_{epoch:02d}"
        save(destination, model, optimizer, step, metrics, {"vocab_size": architecture.vocab_size, "context_length": architecture.context_length})
        if valid_loss < best:
            best = valid_loss
            save(ROOT / "checkpoints" / "sft_practical_v2" / "best", model, optimizer, step, metrics, {"vocab_size": architecture.vocab_size, "context_length": architecture.context_length})
        print(json.dumps(metrics, ensure_ascii=False))
    log = ROOT / "logs" / "sft_practical_v2"; log.mkdir(parents=True, exist_ok=True)
    (log / "metrics.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

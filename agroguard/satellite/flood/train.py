"""Tiny CPU training loop on the included sample chip.

This is not a Sen1Floods11 run. A few steps prove the U-Net and BCEDiceLoss
wire together. Real transfer learning sets encoder_weights to imagenet and
points the dataset at the full archive.
"""

import argparse
from pathlib import Path

import torch
from torch.utils.data import DataLoader

from agroguard.satellite.flood.dataset import SampleChipDataset
from agroguard.satellite.flood.infer import CONFIG_PATH, load_config
from agroguard.satellite.flood.model import BCEDiceLoss, build_unet

CHECKPOINT = Path(__file__).resolve().parent / "checkpoints" / "sample.pt"


def train_sample(config=None, steps=None, checkpoint=None):
    cfg = load_config(config)
    steps = int(steps or cfg["sample_steps"])
    dataset = SampleChipDataset(repeats=int(cfg["sample_repeats"]))
    loader = DataLoader(dataset, batch_size=1, shuffle=False)
    model = build_unet(
        encoder=cfg["encoder"],
        encoder_weights=cfg.get("encoder_weights"),
        in_channels=2,
        classes=1,
    )
    model.train()
    loss_fn = BCEDiceLoss()
    optim = torch.optim.Adam(model.parameters(), lr=float(cfg["learning_rate"]))
    last = None
    step = 0
    while step < steps:
        for image, target in loader:
            optim.zero_grad()
            loss = loss_fn(model(image), target)
            loss.backward()
            optim.step()
            last = float(loss.detach())
            step += 1
            if step >= steps:
                break
    path = Path(checkpoint or CHECKPOINT)
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "method": "unet", "steps": steps}, path)
    return {"loss": last, "checkpoint": str(path), "steps": steps}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Sample U-Net loop on one chip.")
    parser.add_argument("--sample", action="store_true", help="Train on the included chip.")
    parser.add_argument("--config", type=Path, default=CONFIG_PATH)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--checkpoint", type=Path, default=CHECKPOINT)
    args = parser.parse_args(argv)
    if not args.sample:
        parser.error("Pass --sample. Full Sen1Floods11 training is not wired here.")
    result = train_sample(args.config, args.steps, args.checkpoint)
    print(f"steps={result['steps']}  loss={result['loss']:.4f}  -> {result['checkpoint']}")


if __name__ == "__main__":
    main()

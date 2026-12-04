"""One-chip dataset for the sample training loop."""

import numpy as np
import torch
from torch.utils.data import Dataset

from agroguard.satellite.flood.sample_chip import load_chip


class SampleChipDataset(Dataset):
    def __init__(self, path=None, repeats=8, seed=11):
        vv, vh, mask = load_chip(path)
        self.vv = vv.astype(np.float32)
        self.vh = vh.astype(np.float32)
        self.mask = mask.astype(np.float32)
        self.repeats = repeats
        self.rng = np.random.default_rng(seed)

    def __len__(self):
        return self.repeats

    def __getitem__(self, index):
        noise = self.rng.normal(0, 0.01, self.vv.shape).astype(np.float32)
        image = np.stack([np.clip(self.vv + noise, 0, 1), self.vh], axis=0)
        target = self.mask[None, ...]
        return torch.from_numpy(image), torch.from_numpy(target)

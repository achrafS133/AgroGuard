"""Train-time augmentation and D4 test-time augmentation (ETCI slide p16)."""

from __future__ import annotations

import numpy as np


def random_flip_rotate(image: np.ndarray, mask: np.ndarray, rng: np.random.Generator):
    """Apply one random D4 transform to a (C,H,W) image and (H,W) mask."""
    k = int(rng.integers(0, 4))
    image = np.rot90(image, k, axes=(1, 2)).copy()
    mask = np.rot90(mask, k).copy()
    if rng.random() < 0.5:
        image = image[:, :, ::-1].copy()
        mask = mask[:, ::-1].copy()
    if rng.random() < 0.5:
        image = image[:, ::-1, :].copy()
        mask = mask[::-1, :].copy()
    return image, mask


def tta_d4_mean(predict_fn):
    """Wrap a ``predict_fn(image CHW) -> HxW probs`` with eight D4 averages."""

    def wrapped(image: np.ndarray) -> np.ndarray:
        accum = np.zeros(image.shape[1:], dtype=np.float32)
        chw = image
        for k in range(4):
            rotated = np.rot90(chw, k, axes=(1, 2))
            for flip in (None, "h", "v", "hv"):
                sample = rotated
                if flip in ("h", "hv"):
                    sample = sample[:, :, ::-1]
                if flip in ("v", "hv"):
                    sample = sample[:, ::-1, :]
                pred = predict_fn(sample)
                pred = _inverse_d4(pred, k, flip)
                accum += pred
        return accum / 8.0

    return wrapped


def _inverse_d4(prob: np.ndarray, k: int, flip: str | None) -> np.ndarray:
    out = prob
    if flip in ("v", "hv"):
        out = np.flipud(out)
    if flip in ("h", "hv"):
        out = np.fliplr(out)
    return np.rot90(out, -k)
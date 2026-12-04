"""U-Net flood head and the combined BCE + Dice loss.

segmentation_models_pytorch is imported only when a model is built, so the
loss can be tested without the satellite extra installed.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F


class BCEDiceLoss(nn.Module):
    """L = λ BCE + (1 − λ) (1 − soft Dice), on logits."""

    def __init__(self, bce_weight=0.5, eps=1e-6):
        super().__init__()
        self.bce_weight = bce_weight
        self.eps = eps

    def forward(self, logits, target):
        bce = F.binary_cross_entropy_with_logits(logits, target)
        probs = torch.sigmoid(logits)
        intersection = (probs * target).sum()
        dice = (2 * intersection + self.eps) / (probs.sum() + target.sum() + self.eps)
        return self.bce_weight * bce + (1 - self.bce_weight) * (1 - dice)


def build_unet(encoder="resnet34", encoder_weights=None, in_channels=2, classes=1):
    import segmentation_models_pytorch as smp

    weights = encoder_weights or None
    if weights in ("null", "none", "None"):
        weights = None
    return smp.Unet(
        encoder_name=encoder,
        encoder_weights=weights,
        in_channels=in_channels,
        classes=classes,
    )

"""CRF post-processing for flood probability maps (ETCI / pydensecrf)."""

from __future__ import annotations

import numpy as np


def refine_with_crf(
    image: np.ndarray,
    probability: np.ndarray,
    *,
    n_iters: int = 5,
) -> np.ndarray:
    """Dense CRF refinement on a 2-channel (VV,VH) guide and float probability.

    ``image`` is (2, H, W) in [0, 1]. Returns refined probabilities in [0, 1].
    Falls back to the input map when pydensecrf is not installed.
    """
    try:
        import pydensecrf.densecrf as dcrf
        from pydensecrf.utils import create_pairwise_bilateral, create_pairwise_gaussian, unary_from_softmax
    except ImportError:
        return probability.astype(np.float32)

    h, w = probability.shape
    labels = 2
    unary = np.stack([1.0 - probability, probability], axis=0)
    unary = unary_from_softmax(unary.reshape(labels, -1))
    d = dcrf.DenseCRF2D(w, h, labels)
    d.setUnaryEnergy(unary)
    d.addPairwiseEnergy(create_pairwise_gaussian(sxy=3, compat=3))
    guide = np.ascontiguousarray(image.transpose(1, 2, 0))
    d.addPairwiseEnergy(create_pairwise_bilateral(sxy=40, srgb=5, rgbim=guide, compat=5))
    q = d.inference(n_iters)
    refined = np.array(q[1], dtype=np.float32).reshape(h, w)
    return refined
# monitoring/gradient.py
"""
Runtime gradient monitoring for model extraction attacks.

Copyright © 2026 Bivash Kumar (CyberdudeBivash). All rights reserved.
"""

from contextlib import contextmanager
import torch

@contextmanager
def monitor_gradients(model):
    grads = []

    def hook(grad):
        grads.append(grad.norm().item())
        if grad.norm() > 10.0:  # Threshold for anomaly
            raise ValueError("Gradient anomaly detected – potential extraction attack")

    handles = []
    for param in model.parameters():
        handles.append(param.register_hook(hook))

    try:
        yield
    finally:
        for h in handles:
            h.remove()

    avg_grad = sum(grads) / len(grads) if grads else 0
    logging.info(f"Average gradient norm: {avg_grad}")
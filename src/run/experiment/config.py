"""
Experiment templates and model sizing utilities.

Experiment templates are factory functions that return pre-configured
``ExperimentConfig`` instances.
"""

from __future__ import annotations

import json
from pathlib import Path

from src.run.util.config import (
    ExperimentConfig,
    DataConfig,
    DataLabelConfig,
    ModelConfig,
    RunConfig,
)


# --------------------------------------------------------------------------- #
# Experiment templates                                                         #
# --------------------------------------------------------------------------- #

root_dir = Path("src").absolute()

def GetStoriesConfig(num_aux: int = 4) -> ExperimentConfig:
    """Small-scale TinyStories experiment for fast iteration and debugging."""

    data_dir = root_dir / "data/stories"
    metadata = json.load(open(data_dir / "metadata.json"))
    all_labels = sorted(metadata["all"]["labels"])
    aux_labels = all_labels[:num_aux]

    config = ExperimentConfig(
        model=ModelConfig(
            ctx_len=256,
            vocab_size=4096,
            num_layers=8,
            num_heads=8,
            num_key_value=2,
            attn_bias=True,
            mlp_dim=512 * 4,
            eos_token_id=1,
        ),
        data=DataConfig(
            dirs=[data_dir],
            aux=DataLabelConfig(labels=aux_labels),
        ),
        run=RunConfig(
            warmup_prc=0.1,
            decay_prc=0.1,
            micro_batch_size=128, 
            target_effective_batch_size=128,
            accumulation_steps=1),
    )

    return config


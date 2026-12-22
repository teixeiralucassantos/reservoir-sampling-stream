"""Reservoir sampling for unknown-size streams, built from scratch."""

from .reservoir import ReservoirSamplingError, sample_stream

__version__ = "0.1.0"

__all__ = ["ReservoirSamplingError", "sample_stream"]

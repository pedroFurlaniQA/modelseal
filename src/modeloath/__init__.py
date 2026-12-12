"""modeloath: integrity and authenticity verification for AI datasets and models."""

__version__ = "0.12.0"

from .loadguard import ModelOathBlocked, guard, unguard, unguarded  # noqa: E402

__all__ = ["ModelOathBlocked", "__version__", "guard", "unguard", "unguarded"]

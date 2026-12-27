"""
AETHER ADAS 2.0 — Research Architecture Namespace (F00 Shared Engineering Foundation).

CPU-only core package; zero PyTorch, Transformers, CUDA, or CARLA imports.
Legacy v1 application code remains isolated and unmodified outside this namespace.
"""

from .core import F00_VERSION, SCHEMA_VERSION

__version__ = F00_VERSION
__schema_version__ = SCHEMA_VERSION

__all__ = ["__version__", "__schema_version__", "F00_VERSION", "SCHEMA_VERSION"]

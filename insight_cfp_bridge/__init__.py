"""insight-cfp-bridge — Auto-encode insight engine discoveries as FLUX tiles."""

from .bridge import InsightCfpBridge, CfpTile
from .discovery_types import Discovery

__all__ = ["InsightCfpBridge", "CfpTile", "Discovery"]
__version__ = "0.1.0"

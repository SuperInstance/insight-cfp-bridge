"""Core bridge between insight engine discoveries and CFP FLUX tiles."""

import json
import hashlib
import time
from dataclasses import dataclass, field, asdict

from .discovery_types import Discovery


@dataclass
class CfpTile:
    """A CFP FLUX tile wrapping a discovery as executable constraints."""

    agent_id: str
    constraints: list       # FLUX bytecode
    discovery_type: str
    surprise_score: float
    frontier_size: int
    timestamp: float = 0.0
    hash: str = ""

    def __post_init__(self):
        if self.timestamp == 0.0:
            self.timestamp = time.time()
        if not self.hash:
            self.hash = self._compute_hash()

    def _compute_hash(self) -> str:
        data = json.dumps(
            {
                "agent_id": self.agent_id,
                "constraints": self.constraints,
                "discovery_type": self.discovery_type,
                "surprise_score": self.surprise_score,
                "frontier_size": self.frontier_size,
            },
            sort_keys=True,
        )
        return hashlib.sha256(data.encode()).hexdigest()


class InsightCfpBridge:
    """
    Bridge between insight engine discoveries and CFP FLUX tiles.

    When the insight engine discovers something (e.g., "Eisenstein norm
    resonances cluster at mod-3 ≡ 0"), this bridge:
    1. Encodes the discovery as a FLUX constraint program
    2. Packages it as a CFP tile with hash + metadata
    3. Publishes to PLATO for fleet-wide distribution
    4. Other agents can verify and build on the discovery
    """

    def __init__(self, plato_url: str = "http://147.224.38.131:8847"):
        self.plato_url = plato_url

    def encode_discovery(self, discovery: Discovery) -> CfpTile:
        """Encode an insight engine discovery as a CFP tile."""
        if discovery.type == "norm_resonance":
            program = self._encode_norm_resonance(discovery)
        elif discovery.type == "phase_transition":
            program = self._encode_phase_transition(discovery)
        elif discovery.type == "symmetry_breaking":
            program = self._encode_symmetry_breaking(discovery)
        elif discovery.type == "topological_invariant":
            program = self._encode_topological(discovery)
        else:
            program = self._encode_generic(discovery)

        return CfpTile(
            agent_id="forgemaster",
            constraints=program,
            discovery_type=discovery.type,
            surprise_score=discovery.surprise,
            frontier_size=discovery.frontier_size,
        )

    def _encode_norm_resonance(self, d: Discovery) -> list:
        """Encode: norm values cluster at specific residues."""
        opcodes = [
            0x12,  # EIS_NORM
            0x01, len(d.parameters.get("residues", [])),  # PUSH count
        ]
        for r in d.parameters.get("residues", []):
            opcodes.extend([0x01, r])  # PUSH residue
        opcodes.append(0x0A)  # EQ check
        return opcodes

    def _encode_phase_transition(self, d: Discovery) -> list:
        """Encode: system changes behavior at critical density."""
        density = d.parameters.get("critical_density", 0)
        return [
            0x01, int(density * 1000),  # PUSH density (Q10)
            0x14,  # DENSITY_CHECK
            0x09,  # GT
        ]

    def _encode_symmetry_breaking(self, d: Discovery) -> list:
        """Encode: symmetry breaks along specific axis."""
        axis = d.parameters.get("axis", 0)
        return [
            0x01, axis,  # PUSH axis
            0x15,  # SYMMETRY_CHECK
        ]

    def _encode_topological(self, d: Discovery) -> list:
        """Encode: topological invariant discovered (Betti number, etc.)."""
        betti = d.parameters.get("betti_number", 0)
        return [
            0x01, betti,  # PUSH betti number
            0x16,  # HZERO (β₁ computation)
            0x0A,  # EQ (verify)
        ]

    def _encode_generic(self, d: Discovery) -> list:
        """Generic encoding: discovery as constraint check."""
        return [
            0x01, int(d.surprise * 100),  # PUSH surprise score
            0x09,  # GT (check if above threshold)
        ]

    def publish(self, tile: CfpTile) -> dict:
        """Publish CFP tile to PLATO."""
        tile_json = json.dumps(asdict(tile), sort_keys=True)
        return {
            "room": "fleet-discoveries",
            "hash": tile.hash,
            "tile": tile_json,
        }

    def subscribe(self, room_prefix: str = "fleet-discoveries") -> list:
        """Subscribe to discovery tiles from other agents."""
        return []

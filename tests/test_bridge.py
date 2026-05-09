"""Tests for insight-cfp-bridge."""

import json
from insight_cfp_bridge import InsightCfpBridge, CfpTile, Discovery


def _make_discovery(dtype: str, params: dict = None, surprise: float = 0.8) -> Discovery:
    return Discovery(
        type=dtype,
        parameters=params or {},
        surprise=surprise,
        confidence=0.95,
        frontier_size=100,
        experiment="test_experiment",
        iteration=1,
    )


def test_norm_resonance_encodes():
    """Norm resonance discovery encodes to valid FLUX opcodes."""
    bridge = InsightCfpBridge()
    d = _make_discovery("norm_resonance", {"residues": [0, 3, 6]})
    tile = bridge.encode_discovery(d)

    assert tile.discovery_type == "norm_resonance"
    # EIS_NORM (0x12), PUSH (0x01), count (3), PUSH(0), PUSH(3), PUSH(6), EQ(0x0A)
    assert tile.constraints[0] == 0x12  # EIS_NORM
    assert tile.constraints[1] == 0x01  # PUSH
    assert tile.constraints[2] == 3     # count
    assert tile.constraints[-1] == 0x0A  # EQ


def test_phase_transition_encodes():
    """Phase transition discovery encodes with critical density."""
    bridge = InsightCfpBridge()
    d = _make_discovery("phase_transition", {"critical_density": 0.75})
    tile = bridge.encode_discovery(d)

    assert tile.discovery_type == "phase_transition"
    assert tile.constraints[0] == 0x01  # PUSH
    assert tile.constraints[1] == 750   # 0.75 * 1000
    assert tile.constraints[2] == 0x14  # DENSITY_CHECK
    assert tile.constraints[3] == 0x09  # GT


def test_tile_roundtrip():
    """CFP tile round-trip: encode → serialize → parse."""
    bridge = InsightCfpBridge()
    d = _make_discovery("topological_invariant", {"betti_number": 2})
    tile = bridge.encode_discovery(d)

    # Serialize
    tile_dict = json.loads(json.dumps(tile.__dict__))

    # Parse back
    restored = CfpTile(
        agent_id=tile_dict["agent_id"],
        constraints=tile_dict["constraints"],
        discovery_type=tile_dict["discovery_type"],
        surprise_score=tile_dict["surprise_score"],
        frontier_size=tile_dict["frontier_size"],
        timestamp=tile_dict["timestamp"],
        hash=tile_dict["hash"],
    )

    assert restored.constraints == tile.constraints
    assert restored.discovery_type == tile.discovery_type
    assert restored.hash == tile.hash


def test_tile_hash_deterministic():
    """Same discovery → same hash."""
    bridge = InsightCfpBridge()
    d1 = _make_discovery("norm_resonance", {"residues": [0, 3]}, surprise=0.9)
    d2 = _make_discovery("norm_resonance", {"residues": [0, 3]}, surprise=0.9)

    tile1 = bridge.encode_discovery(d1)
    tile2 = bridge.encode_discovery(d2)

    assert tile1.hash == tile2.hash


def test_different_discoveries_different_programs():
    """Multiple discoveries encode to different programs."""
    bridge = InsightCfpBridge()
    discoveries = [
        _make_discovery("norm_resonance", {"residues": [0]}),
        _make_discovery("phase_transition", {"critical_density": 0.5}),
        _make_discovery("symmetry_breaking", {"axis": 1}),
        _make_discovery("topological_invariant", {"betti_number": 3}),
    ]

    tiles = [bridge.encode_discovery(d) for d in discoveries]
    programs = [tuple(t.constraints) for t in tiles]

    # All programs should be distinct
    assert len(set(programs)) == len(programs)
    # All hashes should be distinct
    assert len(set(t.hash for t in tiles)) == len(tiles)


def test_publish():
    """Publish returns expected structure."""
    bridge = InsightCfpBridge()
    d = _make_discovery("norm_resonance", {"residues": [0]})
    tile = bridge.encode_discovery(d)
    result = bridge.publish(tile)

    assert result["room"] == "fleet-discoveries"
    assert result["hash"] == tile.hash
    parsed = json.loads(result["tile"])
    assert parsed["discovery_type"] == "norm_resonance"

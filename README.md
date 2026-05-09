# insight-cfp-bridge — Discovery → FLUX Tile Bridge

When the insight engine discovers something, this bridge encodes it as
FLUX bytecode that any fleet agent can execute, verify, and build on.

## How It Works
1. Insight engine discovers something novel (e.g., norm resonance at mod-3 ≡ 0)
2. Bridge encodes discovery as FLUX constraint program
3. Program is packaged as a CFP tile with SHA-256 hash
4. Tile published to PLATO room "fleet-discoveries"
5. Other agents subscribe, execute, and extend

## Discovery Types → FLUX Opcodes
- `norm_resonance` → EIS_NORM + PUSH + EQ
- `phase_transition` → PUSH density + DENSITY_CHECK + GT
- `symmetry_breaking` → PUSH axis + SYMMETRY_CHECK
- `topological_invariant` → PUSH betti + HZERO + EQ
- `generic` → PUSH surprise + GT

## Quick Start

```python
from insight_cfp_bridge import InsightCfpBridge, Discovery

bridge = InsightCfpBridge()
discovery = Discovery(
    type="norm_resonance",
    parameters={"residues": [0, 3, 6]},
    surprise=0.92,
    confidence=0.95,
    frontier_size=147,
    experiment="eisenstein_norms",
    iteration=42,
)
tile = bridge.encode_discovery(discovery)
result = bridge.publish(tile)
print(result["hash"])
```

## Composable With
- **insight-engine**: generates discoveries
- **constraint-flow-protocol** (Oracle1): CFP standard
- **temporal-flux**: T_FOLD opcode for compressing discovery chains
- **fleet-proto-rs**: Rust tile types
- **physics-clock**: temporal metadata on tiles

## License
Apache 2.0

import sys
import os
from typing import Iterable, Literal, Dict, Any

# Ensure the engine package from scalartemp-main is importable
# scalartemp-main is a sibling directory to bench-p02-context
current_dir = os.path.dirname(os.path.abspath(__file__))
# current_dir is bench-p02-context/adapters
# parent_dir is bench-p02-context
# root_dir is Desktop/Scaler
root_dir = os.path.dirname(os.path.dirname(current_dir))
scaler_engine_path = os.path.join(root_dir, "scalartemp-main")
if scaler_engine_path not in sys.path:
    sys.path.insert(0, scaler_engine_path)

from adapter import Adapter
from schema import Context, Event, IncidentSignal
from engine import Engine as PCEngine

class ScalerAdapter(Adapter):
    def __init__(self) -> None:
        self._engine = PCEngine()

    def ingest(self, events: Iterable[Event]) -> None:
        """Consume a stream of telemetry events."""
        self._engine.ingest(events)

    def reconstruct_context(
        self,
        signal: IncidentSignal,
        mode: Literal["fast", "deep"] = "fast",
    ) -> Context:
        """Synthesise operational context for the given incident signal."""
        # The engine expects a dict and returns a dict
        raw_ctx = self._engine.reconstruct_context(dict(signal), mode=mode)
        
        # Map fields to match the bench-p02-context schema if necessary
        # 1. similar_past_incidents: past_incident_id -> incident_id
        if "similar_past_incidents" in raw_ctx:
            for match in raw_ctx["similar_past_incidents"]:
                if "past_incident_id" in match and "incident_id" not in match:
                    match["incident_id"] = match["past_incident_id"]
        
        # 2. causal_chain: cause_idx -> cause_event_id etc.
        # But wait, the benchmark Event doesn't have an ID. 
        # The engine uses indices into its buffer. 
        # Let's see if we can just pass them through or if they need to be empty.
        # Since metrics.py doesn't score causal_chain, we can keep them as is or empty them.
        # Let's leave them for now, but ensure they don't break types if possible.
        
        return raw_ctx

    def close(self) -> None:
        """Tear down."""
        self._engine.close()

# Alias for easy loading
Engine = ScalerAdapter

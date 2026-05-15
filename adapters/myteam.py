"""
Benchmark adapter for the Persistent Context Engine (scalartemp-main).

Usage:
    python self_check.py --adapter adapters.myteam:Engine --quick
    python run.py --adapter adapters.myteam:Engine --mode fast --seeds 42 101
"""
from __future__ import annotations

import os
import sys
from typing import Any, Dict, Iterable, Literal

# scalartemp-main is sibling to bench-p02-context
_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_engine_root = os.path.join(_root, "scalartemp-main")
if _engine_root not in sys.path:
    sys.path.insert(0, _engine_root)

from adapter import Adapter
from engine import Engine as PersistentContextEngine
from schema import Context, Event, IncidentSignal


class Engine(Adapter):
    """Thin shim over scalartemp-main Persistent Context Engine."""

    def __init__(self) -> None:
        self._engine = PersistentContextEngine()

    def ingest(self, events: Iterable[Event]) -> None:
        self._engine.ingest(events)

    def reconstruct_context(
        self,
        signal: IncidentSignal,
        mode: Literal["fast", "deep"] = "fast",
    ) -> Context:
        return self._engine.reconstruct_context(dict(signal), mode=mode)

    def close(self) -> None:
        self._engine.close()

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, Optional
from app.sandbox.simulated_tool_store import SimulatedToolStore


@dataclass(frozen=True)
class SandboxOutcome:
    sandbox_executed: bool
    simulated_result: Optional[Dict[str, Any]]
    safe_to_proceed: bool
    notes: str


class SandboxExecutor:
    def __init__(self, simulation_store: SimulatedToolStore):
        self.simulation_store = simulation_store

    def run_sandbox(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
    ) -> SandboxOutcome:
        simulation = self.simulation_store.get(tool_name)
        if simulation is None:
            return SandboxOutcome(
                sandbox_executed=False,
                simulated_result=None,
                safe_to_proceed=False,
                notes="no_sandbox_simulation_available",
            )

        return SandboxOutcome(
            sandbox_executed=True,
            simulated_result=simulation.result,
            safe_to_proceed=True,
            notes=simulation.description,
        )

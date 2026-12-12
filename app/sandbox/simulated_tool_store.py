from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass(frozen=True)
class SimulatedResult:
    simulated: bool
    result: Dict[str, Any]
    description: str


class SimulatedToolStore:
    def __init__(self):
        self.simulations: Dict[str, SimulatedResult] = {}

    def register_simulation(
        self,
        tool_name: str,
        result: Dict[str, Any],
        description: str,
    ):
        self.simulations[tool_name] = SimulatedResult(
            simulated=True,
            result=result,
            description=description,
        )

    def get(self, tool_name: str) -> Optional[SimulatedResult]:
        return self.simulations.get(tool_name)

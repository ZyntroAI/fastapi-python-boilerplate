from dataclasses import dataclass, field
from typing import Any
from app.agents.base import Agent

@dataclass
class AgentDefinition:
    agent_id: str
    capabilities: set[str]
    permissions: set[str]
    provider: str
    agent: Agent
    enabled: bool = True

class AgentRegistry:
    def __init__(self):
        self._agents: dict[str, AgentDefinition] = {}

    def register(self, definition: AgentDefinition):
        if definition.agent_id in self._agents:
            raise ValueError(f"Agent '{definition.agent_id}' already registered")
        self._agents[definition.agent_id] = definition

    def get(self, agent_id: str) -> AgentDefinition:
        agent = self._agents.get(agent_id)
        if not agent or not agent.enabled:
            raise KeyError(f"Agent '{agent_id}' unavailable")
        return agent

    def find_by_capability(self, capability: str) -> list[AgentDefinition]:
        return [a for a in self._agents.values() if a.enabled and capability in a.capabilities]

    def list_agents(self) -> list[dict[str, Any]]:
        return [{"agent_id": a.agent_id, "capabilities": sorted(a.capabilities),
                 "provider": a.provider, "enabled": a.enabled}
                for a in self._agents.values()]

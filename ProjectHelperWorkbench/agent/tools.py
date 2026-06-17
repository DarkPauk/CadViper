# tools.py — registry of agent-callable "tools".
#
# Each Tool wraps one capability the (future) FreeCAD agent can invoke. The
# metadata (name, description, parameters) is shaped like an LLM tool/function
# schema, so wiring up an API later is a drop-in step — see agent/controller.py.
#
# Tools delegate to the services layer. They never import PySide and never call
# any network/LLM API, so this module is import-safe inside FreeCAD.

from dataclasses import dataclass, field
from typing import Callable

from services import document_reader, geometry_actions


@dataclass(frozen=True)
class Tool:
    """A single capability the agent can call.

    Attributes
    ----------
    name:        Stable identifier the agent references (snake_case).
    description: One-line natural-language summary, used for tool selection.
    run:         Callable that performs the work and returns list[str] output.
    parameters:  JSON-schema-style properties dict (empty = takes no arguments).
    """

    name: str
    description: str
    run: Callable[..., list]
    parameters: dict = field(default_factory=dict)

    def to_schema(self) -> dict:
        """Return an LLM-style function/tool schema for this tool."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": self.parameters,
                "required": list(self.parameters.keys()),
            },
        }


# ---------------------------------------------------------------------------
# Tool registry — register new capabilities here as the add-on grows.
# Add a function in services/, then add a Tool entry below; it becomes available
# to both the UI (Agent tab) and any future LLM-backed agent.
# ---------------------------------------------------------------------------

TOOLS = [
    Tool(
        name="analyze_selection",
        description=(
            "Inspect the currently selected FreeCAD object(s): name, label, "
            "type, placement, and bounding box."
        ),
        run=document_reader.analyze_selection,
    ),
    Tool(
        name="list_document_objects",
        description=(
            "List every object in the active document with its type and "
            "visibility."
        ),
        run=document_reader.list_document_objects,
    ),
    Tool(
        name="create_test_box",
        description=(
            "Insert a 20x15x10 mm Part::Box into the active document and "
            "recompute."
        ),
        run=geometry_actions.create_test_box,
    ),
]

# Lookup by name for fast dispatch from the controller / future LLM tool-calls.
TOOL_REGISTRY = {tool.name: tool for tool in TOOLS}


def get_tool(name: str):
    """Return the Tool with the given name, or None if unknown."""
    return TOOL_REGISTRY.get(name)


def tool_schemas() -> list:
    """Return LLM-style schemas for all tools (for future API integration)."""
    return [tool.to_schema() for tool in TOOLS]

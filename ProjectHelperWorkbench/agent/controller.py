# controller.py — the agent loop seam.
#
# Right now this is an OFFLINE stub: it routes a user message to a tool using
# simple keyword matching. There is no LLM, no network, and no API keys. It
# exists so the UI can already talk to an "agent" and so the integration point
# is unambiguous.
#
# To turn this into a real FreeCAD agent later, replace `_route()` with a call
# to your LLM of choice: pass the user message plus `tools.tool_schemas()` as
# the available tools, then dispatch the model's chosen tool through
# `tools.get_tool(name).run(**args)`. Nothing in the UI or services layer needs
# to change.

from agent import tools


class AgentController:
    """Translates natural-language messages into tool calls.

    The current implementation is deterministic and offline. The public surface
    (`handle_message`) is what a real, LLM-backed agent would also expose, so
    swapping the internals is non-breaking.
    """

    def handle_message(self, message: str) -> list:
        """Return output lines (list[str]) for a single user message."""
        text = (message or "").strip()
        if not text:
            return ["(say something — try 'help')"]

        if text.lower() in ("help", "?", "tools"):
            return self._help()

        tool = self._route(text)
        if tool is None:
            return [
                f"I don't have a tool for: {text!r}",
                "Type 'help' to see what I can do.",
            ]

        return [f"-> running tool: {tool.name}", ""] + list(tool.run())

    # ------------------------------------------------------------------
    # Internal — replace _route with an LLM call to build the real agent.
    # ------------------------------------------------------------------

    def _route(self, text: str):
        """Offline keyword router. Swap for an LLM tool-call in the future."""
        lowered = text.lower()
        if any(k in lowered for k in ("select", "analyz", "inspect")):
            return tools.get_tool("analyze_selection")
        if any(k in lowered for k in ("list", "objects", "document")):
            return tools.get_tool("list_document_objects")
        if any(k in lowered for k in ("box", "create", "test")):
            return tools.get_tool("create_test_box")
        return None

    def _help(self) -> list:
        lines = ["I can run these tools:", ""]
        for tool in tools.TOOLS:
            lines.append(f"  - {tool.name}: {tool.description}")
        lines.append("")
        lines.append(
            "Try: 'analyze my selection', 'list objects', or 'create a box'."
        )
        return lines

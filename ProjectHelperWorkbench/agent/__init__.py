# agent package — the seam between the UI and FreeCAD capabilities.
#
# This layer wraps the `services` functions as discrete, described "tools" and
# decides which one runs for a given request. Today the decision is made offline
# (simple keyword routing in controller.py); an LLM-backed agent slots in here
# later without touching the UI or services layers.
#
# Rule: no PySide imports and no network/LLM API calls in this package (yet).

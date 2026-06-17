# Project Structure

CadViper is intentionally layered so each concern is isolated and the codebase
can grow into a FreeCAD agent without rewrites.

## Directory tree

```
cadtool/
├── README.md                       # Project overview
├── deploy.md                       # Installation / deployment
├── structure.md                    # This document
└── ProjectHelperWorkbench/         # The FreeCAD add-on
    ├── Init.py                     # Startup hook (non-GUI). Registers import type.
    ├── InitGui.py                  # GUI hook. Registers the workbench + toolbar/menu.
    ├── package.xml                 # Addon Manager metadata.
    ├── README.md                   # Add-on-specific usage/debug notes.
    ├── commands/                   # FreeCAD GUI commands (toolbar/menu entry points).
    │   └── open_helper.py          # Opens/raises the helper panel.
    ├── ui/                         # PySide widgets only — no FreeCAD doc logic.
    │   └── helper_window.py        # Dockable panel: Tools tab + Agent tab.
    ├── services/                   # All FreeCAD document logic — no PySide.
    │   ├── document_reader.py      # Read-only introspection (selection, listing).
    │   └── geometry_actions.py     # Document mutations (create geometry, recompute).
    └── agent/                      # Agent seam — wraps services as callable tools.
        ├── tools.py                # Tool registry + LLM-style schemas.
        └── controller.py           # Offline router today; LLM call goes here later.
```

## Layers and the dependency rule

Dependencies point one direction only — **outer layers depend on inner ones,
never the reverse:**

```
commands ──►  ui  ──►  agent  ──►  services  ──►  FreeCAD
              └──────────────────►
```

| Layer | May import | Must NOT import | Responsibility |
|---|---|---|---|
| `commands` | `FreeCADGui`, `ui` | services internals | Register and launch GUI entry points. |
| `ui` | PySide, `agent`, `services` | FreeCAD document types | Widgets + user interaction only. |
| `agent` | `services` | PySide, network/LLM APIs | Describe + dispatch capabilities as tools. |
| `services` | `FreeCAD` | PySide | Read and mutate documents; return plain strings. |

Two rules keep the design clean:

1. **Services never import PySide.** They return `list[str]`, so the UI never
   needs to know FreeCAD types and the services can be called headless.
2. **UI never imports FreeCAD document types.** It talks to `services` directly
   (Tools tab) and to `agent` (Agent tab).

## Data flow

**Tools tab (direct):**
```
button click → ui.helper_window handler → services.*() → list[str] → text area
```

**Agent tab (through the agent seam):**
```
user message → AgentController.handle_message()
            → route to a Tool (keyword match today; LLM later)
            → Tool.run() → services.*() → list[str] → transcript
```

## The agent seam

`agent/tools.py` exposes every capability as a `Tool` with a `name`,
`description`, `parameters` schema, and a `run` callable. `tool_schemas()`
returns those in the shape an LLM tool/function-calling API expects.

`agent/controller.py` is the **only** place that decides *which* tool runs.
Today that decision is offline keyword matching. To build the real agent:

1. In `AgentController._route` (or a new method), call your LLM with the user
   message and `tools.tool_schemas()`.
2. Dispatch the model's chosen tool via `tools.get_tool(name).run(**args)`.
3. Feed the returned strings back to the model / user.

No other file changes — the UI already speaks to the controller, and the
services already do the FreeCAD work.

## Startup flow

```
FreeCAD starts
  → Init.py        (non-GUI: register import type)
  → InitGui.py     (GUI: register ProjectHelperWorkbench, toolbar, menu)
  → user picks "CadViper" workbench
  → Workbench.Initialize() registers the CadViber_OpenHelper command
  → user clicks the command
  → commands/open_helper.py → ui.helper_window.get_or_create_panel()
```

## Design principles

- **One capability = one tool.** Add a function in `services/`, then register it
  in `agent/tools.py`; it becomes available to both the UI and the agent.
- **Strings out (for now).** Every capability returns `list[str]`. When the
  agent needs structured results, evolve `Tool.run` in one place.
- **Lazy GUI imports.** PySide and panel construction are imported only when a
  command runs, keeping FreeCAD startup fast and `Init.py` GUI-free.

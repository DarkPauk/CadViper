# CadViper

CadViper is a FreeCAD add-on (an external Python *workbench*) that adds a
dockable helper panel to FreeCAD. It is also the **foundation for a FreeCAD
agent**: a thin, well-layered codebase whose document logic is already exposed as
discrete, callable "tools", so an LLM-backed assistant can later drive FreeCAD
through the same functions the UI uses today.

> **Status:** basic UI only. The panel works and an *offline* agent preview is
> wired up, but there are **no external API / LLM hookups yet** — everything runs
> locally inside FreeCAD.

## What it does today

- **Analyze selection** — inspect the selected object(s): name, label, type,
  placement, and bounding box.
- **List document objects** — enumerate every object in the active document.
- **Create test box** — insert a 20 × 15 × 10 mm `Part::Box` and recompute.
- **Agent tab (offline preview)** — a chat box that routes plain-language
  messages to the tools above using simple keyword matching. No network, no API
  keys.

## Why "agent foundation"?

The code is split so the *capabilities* are independent of both the UI and any
future agent brain:

- The **services** layer performs all FreeCAD reads/writes and returns plain
  strings.
- The **agent** layer wraps each service capability as a `Tool` with a name,
  description, and parameter schema — the same shape an LLM tool-call expects.
- Turning this into a real agent is a *single, contained change*: replace the
  offline router in `agent/controller.py` with a call to your model of choice,
  passing `agent.tools.tool_schemas()` as the available tools. Nothing in the UI
  or services layer needs to change.

See **[structure.md](structure.md)** for the full architecture and
**[deploy.md](deploy.md)** for installation.

## Quick start

1. Install the add-on — see **[deploy.md](deploy.md)** (copy or symlink the
   `ProjectHelperWorkbench` folder into FreeCAD's `Mod/` directory).
2. Restart FreeCAD.
3. Pick **CadViper** from the workbench dropdown.
4. Click **Open CadViper** (toolbar or the *CadViper* menu) — or
   press `Ctrl+Shift+H`.

## Repository layout

| Path | What it is |
|---|---|
| `ProjectHelperWorkbench/` | The FreeCAD add-on (everything ships from here). |
| `README.md` | This overview. |
| `deploy.md` | How to install / deploy the add-on. |
| `structure.md` | Architecture and directory breakdown. |

## Requirements

- FreeCAD 0.20+ (PySide2) or FreeCAD 1.0+ (PySide6 — auto-detected).
- No external Python packages; uses FreeCAD's bundled interpreter.

## Roadmap

- [x] Dockable helper panel with read + write actions
- [x] Tool registry + offline agent preview
- [ ] LLM-backed agent (replace the offline router in `agent/controller.py`)
- [ ] Richer tool set (sketches, constraints, exports)
- [ ] Structured tool results (typed objects, not just strings)

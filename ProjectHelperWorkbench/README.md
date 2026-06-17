# CadViper Workbench

A FreeCAD external Python workbench that adds a dockable helper panel to any open project.

---

## File overview

| File | Purpose |
|---|---|
| `Init.py` | Loaded at FreeCAD startup (non-GUI). Registers the import type. |
| `InitGui.py` | Loaded when the GUI is available. Registers the workbench class. |
| `commands/open_helper.py` | The single GUI command that opens the panel. |
| `ui/helper_window.py` | PySide dock widget; pure UI, no FreeCAD document logic. |
| `services/document_reader.py` | Read-only introspection: selection info, object listing. |
| `services/geometry_actions.py` | Document mutations: create geometry, recompute. |

---

## Installation

FreeCAD loads addons from its `Mod/` directory.  
Copy **or symlink** the `ProjectHelperWorkbench` folder there:

### Windows
```
%APPDATA%\FreeCAD\Mod\ProjectHelperWorkbench
```
Typical full path:
```
C:\Users\<YourName>\AppData\Roaming\FreeCAD\Mod\ProjectHelperWorkbench
```

### Linux
```
~/.local/share/FreeCAD/Mod/ProjectHelperWorkbench
```

### macOS
```
~/Library/Application Support/FreeCAD/Mod/ProjectHelperWorkbench
```

**Quick copy command (Windows PowerShell):**
```powershell
Copy-Item -Recurse "C:\Users\Rahnar\Documents\cadtool\ProjectHelperWorkbench" `
    "$env:APPDATA\FreeCAD\Mod\ProjectHelperWorkbench"
```

**Quick symlink command (Windows PowerShell, run as Administrator):**
```powershell
New-Item -ItemType Junction `
    -Path "$env:APPDATA\FreeCAD\Mod\ProjectHelperWorkbench" `
    -Target "C:\Users\Rahnar\Documents\cadtool\ProjectHelperWorkbench"
```
A junction (symlink) means edits to the source folder are reflected immediately — no re-copy needed.

---

## Enabling the workbench

1. Restart FreeCAD after copying/symlinking.
2. Open the workbench dropdown (top toolbar, usually showing "Start" or "Part").
3. Select **"CadViper"** from the list.
4. A **"CadViper"** menu and a toolbar button labelled **"Open CadViper"** will appear.
5. Click the button (or use the menu) to open the panel.

---

## Using the panel

| Button | What it does |
|---|---|
| **Analyze selection** | Shows Name, Label, TypeId, Placement, and bounding box for the selected object. |
| **List document objects** | Lists every object in the active document with type and visibility. |
| **Create test box** | Inserts a 20 × 15 × 10 mm Part::Box and recomputes the document. |

The panel is a dock widget: drag it to any side of the FreeCAD window, or float it freely.

---

## Debugging via the FreeCAD Python console

Open the Python console: **View → Panels → Python console**

```python
# Check that the workbench loaded
import FreeCADGui
FreeCADGui.listWorkbenches()   # "ProjectHelperWorkbench" should appear

# Manually run the command
FreeCADGui.runCommand("CadViber_OpenHelper")

# Inspect the active document
import FreeCAD
doc = FreeCAD.ActiveDocument
print(doc.Objects)

# Check selected objects
sel = FreeCADGui.Selection.getSelection()
for obj in sel:
    print(obj.Name, obj.TypeId)

# Reload a module after editing (without restarting FreeCAD)
import importlib, services.document_reader
importlib.reload(services.document_reader)
```

If FreeCAD reports an import error on startup, look at:  
**Help → About FreeCAD → Copy to clipboard** — the log includes Python tracebacks.

You can also read the log file directly:
- Windows: `%APPDATA%\FreeCAD\FreeCAD.log`
- Linux: `~/.local/share/FreeCAD/FreeCAD.log`

---

## Requirements

- FreeCAD 0.20 or newer (PySide2).
- FreeCAD 1.0+ works with PySide6 (auto-detected).
- No external pip packages required — uses only the Python environment bundled with FreeCAD.

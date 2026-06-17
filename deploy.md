# Deploying CadViper

CadViper ships as a self-contained folder: `ProjectHelperWorkbench/`. "Deploying"
means making FreeCAD load that folder as an add-on. There are two ways: a manual
copy/symlink, or the FreeCAD Addon Manager.

---

## 1. Where add-ons live

FreeCAD loads every sub-folder of its user `Mod/` directory at startup:

| OS | `Mod/` directory |
|---|---|
| Windows | `%APPDATA%\FreeCAD\Mod\` |
| Linux | `~/.local/share/FreeCAD/Mod/` |
| macOS | `~/Library/Application Support/FreeCAD/Mod/` |

The goal: `…/Mod/ProjectHelperWorkbench/` should contain `Init.py`, `InitGui.py`,
etc.

---

## 2. Install by copy (simplest)

Use this for a stable install you won't be editing.

**Windows (PowerShell):**
```powershell
Copy-Item -Recurse "C:\Users\Rahnar\Documents\cadtool\ProjectHelperWorkbench" `
    "$env:APPDATA\FreeCAD\Mod\ProjectHelperWorkbench"
```

**Linux:**
```bash
cp -R /path/to/cadtool/ProjectHelperWorkbench \
      ~/.local/share/FreeCAD/Mod/ProjectHelperWorkbench
```

**macOS:**
```bash
cp -R /path/to/cadtool/ProjectHelperWorkbench \
      ~/Library/Application\ Support/FreeCAD/Mod/ProjectHelperWorkbench
```

---

## 3. Install by symlink (best for development)

A symlink/junction means edits to the source folder take effect on the next
FreeCAD restart — no re-copy needed.

**Windows (PowerShell, run as Administrator):**
```powershell
New-Item -ItemType Junction `
    -Path "$env:APPDATA\FreeCAD\Mod\ProjectHelperWorkbench" `
    -Target "C:\Users\Rahnar\Documents\cadtool\ProjectHelperWorkbench"
```

**Linux / macOS:**
```bash
ln -s /path/to/cadtool/ProjectHelperWorkbench \
      ~/.local/share/FreeCAD/Mod/ProjectHelperWorkbench
```

---

## 4. Install via the FreeCAD Addon Manager (`package.xml`)

The add-on includes a `package.xml`, so it can be served as a Git repository and
installed through **Tools → Addon Manager**. This is the path for distributing to
other users: point the Addon Manager at the repository URL and it reads
`package.xml` for the name, version, and workbench entry point.

---

## 5. Verify the install

1. Restart FreeCAD.
2. Open the workbench dropdown — **CadViper** should be listed.
3. Or check from the Python console (**View → Panels → Python console**):
   ```python
   import FreeCADGui
   "ProjectHelperWorkbench" in FreeCADGui.listWorkbenches()
   ```
4. Switch to it and click **Open CadViper** (or press `Ctrl+Shift+H`).

---

## 6. Development loop

With a symlink in place:

1. Edit files under `ProjectHelperWorkbench/`.
2. Restart FreeCAD (simplest), **or** hot-reload a single module from the Python
   console without restarting:
   ```python
   import importlib, services.document_reader
   importlib.reload(services.document_reader)
   ```
   Note: changes to `InitGui.py` or command registration require a full restart.

---

## 7. Troubleshooting

- **Workbench missing after restart** — confirm the folder sits *directly* under
  `Mod/` (i.e. `Mod/ProjectHelperWorkbench/Init.py` exists, not nested one level
  deeper).
- **Import error on startup** — read the traceback in **Help → About FreeCAD →
  Copy to clipboard**, or the log file:
  - Windows: `%APPDATA%\FreeCAD\FreeCAD.log`
  - Linux: `~/.local/share/FreeCAD/FreeCAD.log`
- **PySide import error** — the UI auto-detects PySide2/PySide6; if it still
  fails, check which Qt binding your FreeCAD build ships.

---

## 8. Uninstall

Delete (or unlink) the folder from `Mod/` and restart FreeCAD:

```powershell
Remove-Item -Recurse -Force "$env:APPDATA\FreeCAD\Mod\ProjectHelperWorkbench"
```

---

## Recommended next steps for distribution

- Add a `LICENSE` file (`package.xml` declares MIT; add the actual text).
- Replace the embedded XPM icon in `InitGui.py` with a real icon file.
- Host the folder in a Git repository for Addon Manager installs.

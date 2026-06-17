# Init.py — loaded by FreeCAD at startup (before GUI)
#
# This file is required by FreeCAD's addon discovery mechanism.
# It runs in the non-GUI context; keep it free of PySide imports.
#
# Installation:
#   Copy (or symlink) the ProjectHelperWorkbench folder into:
#     Windows : %APPDATA%\FreeCAD\Mod\ProjectHelperWorkbench
#     Linux   : ~/.local/share/FreeCAD/Mod/ProjectHelperWorkbench
#     macOS   : ~/Library/Application Support/FreeCAD/Mod/ProjectHelperWorkbench
#   Then restart FreeCAD. The workbench will appear in the workbench dropdown.

import FreeCAD

FreeCAD.addImportType("CadViber Project (*.cadviber)", "ProjectHelperWorkbench")

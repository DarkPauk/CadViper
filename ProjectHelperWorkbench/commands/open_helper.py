# open_helper.py — defines the FreeCAD GUI command that opens the helper panel.
#
# A FreeCAD command is a class with GetResources(), IsActive(), and Activated().
# FreeCADGui.addCommand() binds an instance to a string name so the toolbar and
# menu system can reference it.

import FreeCADGui


class OpenHelperCommand:
    """Command: open (or raise) the CadViper dockable panel."""

    def GetResources(self):
        return {
            "MenuText": "Open CadViper",
            "ToolTip": "Open the CadViper panel",
            "Accel": "Ctrl+Shift+H",
        }

    def IsActive(self):
        # The command is always available so the user can open the panel even
        # without an open document (the panel handles that case gracefully).
        return True

    def Activated(self):
        # Import lazily so PySide is only loaded when the command is actually run.
        from ui.helper_window import get_or_create_panel
        panel = get_or_create_panel()
        panel.show()
        panel.raise_()
        panel.activateWindow()

# InitGui.py — loaded by FreeCAD when the GUI is available.
#
# Registers the "CadViper" workbench so it appears in FreeCAD's
# workbench selector.  All GUI-dependent imports belong here, never in Init.py.

import FreeCADGui


class ProjectHelperWorkbench(FreeCADGui.Workbench):
    """CadViper workbench."""

    MenuText = "CadViper"
    ToolTip = "CadViper project helper tools"
    # Icon is a 16×16 XPM string; replace with a real icon path if desired.
    Icon = """
/* XPM */
static char *icon[] = {
"16 16 3 1",
"  c None",
". c #4A90D9",
"+ c #FFFFFF",
"                ",
"  ............  ",
"  .++++++++++.  ",
"  .+........+.  ",
"  .+. CadV  +.  ",
"  .+. iper  +.  ",
"  .+........+.  ",
"  .++++++++++.  ",
"  .++++++++++.  ",
"  .+........+.  ",
"  .+........+.  ",
"  .++++++++++.  ",
"  ............  ",
"                ",
"                ",
"                "};
"""

    def Initialize(self):
        """Called when the workbench is first activated."""
        from commands.open_helper import OpenHelperCommand
        FreeCADGui.addCommand("CadViber_OpenHelper", OpenHelperCommand())

        self.appendToolbar("CadViper", ["CadViber_OpenHelper"])
        self.appendMenu("CadViper", ["CadViber_OpenHelper"])

    def Activated(self):
        """Called every time the workbench is switched to."""
        pass

    def Deactivated(self):
        """Called when the user switches away from this workbench."""
        pass

    def GetClassName(self):
        return "Gui::PythonWorkbench"


FreeCADGui.addWorkbench(ProjectHelperWorkbench())

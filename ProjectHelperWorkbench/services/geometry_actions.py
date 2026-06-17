# geometry_actions.py — document-mutating actions (create, modify geometry).
#
# No PySide imports here; returns lists of strings for the UI to display.

import FreeCAD


def _active_document():
    return FreeCAD.ActiveDocument


def create_test_box() -> list:
    """Insert a Part::Box into the active document and recompute."""
    doc = _active_document()
    if doc is None:
        return [
            "No document is open.",
            "Create a new document with File → New, then try again.",
        ]

    try:
        # Part workbench must be imported before Part::Box objects can be created.
        import Part  # noqa: F401 — side-effect import registers Part types

        box = doc.addObject("Part::Box", "TestBox")
        box.Label = "Test Box"
        box.Length = 20.0   # mm
        box.Width  = 15.0
        box.Height = 10.0

        doc.recompute()

        return [
            f"Created  : {box.Label}  ({box.Name})",
            f"Size     : {box.Length} × {box.Width} × {box.Height} mm",
            "Document recomputed successfully.",
        ]

    except Exception as exc:
        return [
            "Failed to create box.",
            f"Error: {exc}",
            "Make sure the Part workbench is available.",
        ]

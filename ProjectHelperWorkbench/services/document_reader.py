# document_reader.py — read-only introspection of FreeCAD documents.
#
# All functions return a list of strings so the UI layer can display them
# without knowing anything about FreeCAD internals.

import FreeCAD
import FreeCADGui


def _active_document():
    """Return the active document or None."""
    return FreeCAD.ActiveDocument


def analyze_selection() -> list:
    """Return lines describing the currently selected object(s)."""
    doc = _active_document()
    if doc is None:
        return ["No document is open."]

    selection = FreeCADGui.Selection.getSelection()
    if not selection:
        return ["No object is selected.", "Click an object in the 3D view or model tree first."]

    lines = []
    for obj in selection:
        lines.append(f"Name     : {obj.Name}")
        lines.append(f"Label    : {obj.Label}")
        lines.append(f"TypeId   : {obj.TypeId}")

        # Placement — present on almost every Part-derived object
        if hasattr(obj, "Placement"):
            pl = obj.Placement
            pos = pl.Base
            rot = pl.Rotation
            lines.append(
                f"Position : ({pos.x:.3f}, {pos.y:.3f}, {pos.z:.3f})"
            )
            yaw, pitch, roll = rot.toEuler()
            lines.append(
                f"Rotation : yaw={yaw:.2f}°  pitch={pitch:.2f}°  roll={roll:.2f}°"
            )

        # Bounding box — only solid/mesh objects expose .Shape
        if hasattr(obj, "Shape"):
            try:
                bb = obj.Shape.BoundBox
                lines.append(
                    f"BoundBox : X[{bb.XMin:.3f} … {bb.XMax:.3f}]  "
                    f"Y[{bb.YMin:.3f} … {bb.YMax:.3f}]  "
                    f"Z[{bb.ZMin:.3f} … {bb.ZMax:.3f}]"
                )
                lines.append(
                    f"BB Size  : {bb.XLength:.3f} × {bb.YLength:.3f} × {bb.ZLength:.3f} mm"
                )
            except Exception as exc:
                lines.append(f"BoundBox : (unavailable — {exc})")

        lines.append("")  # blank line between objects

    return lines


def list_document_objects() -> list:
    """Return one line per object in the active document."""
    doc = _active_document()
    if doc is None:
        return ["No document is open."]

    objects = doc.Objects
    if not objects:
        return ["The document contains no objects."]

    lines = [f"Document : {doc.Name}  ({len(objects)} object(s))", ""]
    for obj in objects:
        visibility = "visible" if getattr(obj, "Visibility", True) else "hidden"
        lines.append(f"  [{obj.TypeId}]  {obj.Label}  ({obj.Name})  — {visibility}")

    return lines

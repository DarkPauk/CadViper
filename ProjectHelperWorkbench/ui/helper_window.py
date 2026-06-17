# helper_window.py — the main PySide UI panel.
#
# UI logic lives here; all FreeCAD document operations are delegated to the
# services layer (Tools tab) or the agent layer (Agent tab), so this file stays
# widget-only.
#
# PySide compatibility: FreeCAD ships PySide2 on older builds and PySide6 on
# newer ones. We try PySide2 first since that is still the most common build,
# then fall back to PySide6.

try:
    from PySide2.QtWidgets import (
        QDockWidget, QWidget, QVBoxLayout, QHBoxLayout,
        QPushButton, QTextEdit, QLineEdit, QLabel, QTabWidget, QSizePolicy,
    )
    from PySide2.QtCore import Qt
except ImportError:
    from PySide6.QtWidgets import (
        QDockWidget, QWidget, QVBoxLayout, QHBoxLayout,
        QPushButton, QTextEdit, QLineEdit, QLabel, QTabWidget, QSizePolicy,
    )
    from PySide6.QtCore import Qt

import FreeCADGui

# Module-level singleton so re-clicking the toolbar button raises the same
# window instead of spawning a duplicate.
_panel_instance = None


def get_or_create_panel():
    """Return the singleton HelperPanel, creating it if necessary."""
    global _panel_instance
    if _panel_instance is None or not _panel_instance.isVisible():
        # Attach to FreeCAD's main window so the dock integrates properly.
        main_window = FreeCADGui.getMainWindow()
        _panel_instance = HelperPanel(main_window)
    return _panel_instance


class HelperPanel(QDockWidget):
    """Dockable 'CadViper' panel: a Tools tab and an Agent tab."""

    def __init__(self, parent=None):
        super().__init__("CadViper", parent)
        self.setObjectName("CadViberHelperPanel")  # used by FreeCAD to save dock layout
        self.setAllowedAreas(
            Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea | Qt.BottomDockWidgetArea
        )

        self._agent = None  # AgentController, created lazily on first use
        self._build_ui()

        if parent:
            parent.addDockWidget(Qt.RightDockWidgetArea, self)

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self):
        tabs = QTabWidget()
        tabs.addTab(self._build_tools_tab(), "Tools")
        tabs.addTab(self._build_agent_tab(), "Agent")
        self.setWidget(tabs)

    def _build_tools_tab(self):
        """The original direct-action panel: buttons + output area."""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        title_label = QLabel("<b>CadViper</b>")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        # Output area
        self._output = QTextEdit()
        self._output.setReadOnly(True)
        self._output.setPlaceholderText("Output will appear here…")
        self._output.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self._output)

        # Button row
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(4)

        analyze_btn = QPushButton("Analyze selection")
        list_btn = QPushButton("List document objects")
        box_btn = QPushButton("Create test box")

        analyze_btn.setToolTip("Inspect the currently selected FreeCAD object")
        list_btn.setToolTip("List all objects in the active document")
        box_btn.setToolTip("Insert a Part::Box into the active document")

        analyze_btn.clicked.connect(self._on_analyze_selection)
        list_btn.clicked.connect(self._on_list_objects)
        box_btn.clicked.connect(self._on_create_box)

        for btn in (analyze_btn, list_btn, box_btn):
            btn_layout.addWidget(btn)

        layout.addLayout(btn_layout)
        return container

    def _build_agent_tab(self):
        """An offline preview of the agent: a chat box routed to the tools.

        No network, no LLM, no API keys — messages are routed by keyword in
        agent/controller.py. This is the seam where a real agent plugs in later.
        """
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        title_label = QLabel("<b>Agent</b> <i>(offline preview)</i>")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        self._agent_output = QTextEdit()
        self._agent_output.setReadOnly(True)
        self._agent_output.setPlaceholderText(
            "Type a request and press Enter. Try 'help'."
        )
        self._agent_output.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self._agent_output)

        # Input row: text field + Send button
        input_row = QHBoxLayout()
        input_row.setSpacing(4)

        self._agent_input = QLineEdit()
        self._agent_input.setPlaceholderText("Ask the agent… (e.g. 'list objects')")
        self._agent_input.returnPressed.connect(self._on_agent_send)

        send_btn = QPushButton("Send")
        send_btn.setToolTip("Send the message to the (offline) agent")
        send_btn.clicked.connect(self._on_agent_send)

        input_row.addWidget(self._agent_input)
        input_row.addWidget(send_btn)
        layout.addLayout(input_row)

        return container

    # ------------------------------------------------------------------
    # Output helpers
    # ------------------------------------------------------------------

    def _print(self, text: str):
        self._output.append(text)

    def _clear(self):
        self._output.clear()

    def _separator(self):
        self._output.append("─" * 40)

    # ------------------------------------------------------------------
    # Tools-tab handlers — delegate document work to the services layer
    # ------------------------------------------------------------------

    def _on_analyze_selection(self):
        from services.document_reader import analyze_selection
        self._clear()
        self._print("=== Analyze Selection ===")
        for line in analyze_selection():
            self._print(line)
        self._separator()

    def _on_list_objects(self):
        from services.document_reader import list_document_objects
        self._clear()
        self._print("=== Document Objects ===")
        for line in list_document_objects():
            self._print(line)
        self._separator()

    def _on_create_box(self):
        from services.geometry_actions import create_test_box
        self._clear()
        self._print("=== Create Test Box ===")
        for line in create_test_box():
            self._print(line)
        self._separator()

    # ------------------------------------------------------------------
    # Agent-tab handler — delegate routing to the agent controller
    # ------------------------------------------------------------------

    def _agent_controller(self):
        """Create the AgentController lazily (keeps FreeCAD startup light)."""
        if self._agent is None:
            from agent.controller import AgentController
            self._agent = AgentController()
        return self._agent

    def _on_agent_send(self):
        message = self._agent_input.text().strip()
        if not message:
            return
        self._agent_input.clear()

        self._agent_output.append(f"<b>You:</b> {message}")
        for line in self._agent_controller().handle_message(message):
            self._agent_output.append(line)
        self._agent_output.append("")  # spacer between exchanges

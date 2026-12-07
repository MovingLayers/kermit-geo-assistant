import os

from qgis.core import *
from qgis.gui import *
from qgis.PyQt.QtCore import pyqtSignal, QSize
from qgis.PyQt.QtWidgets import QDockWidget, QVBoxLayout, QWidget, QTabWidget, QStackedWidget, QSizePolicy

from ..controllers.mcp_controller_tcp import McpControllerTcp
from ..controllers.mcp_controller_ws import McpControllerWs
from ..controllers.chat_controller import ChatController
from .conn_widget_tcp import ConnWidgetTcp
from .conn_widget_ws import ConnWidgetWs
from .chat_widget import ChatWidget
from ..texts import text

# The tab for a local LLM is not part of the delivered plugin. Set to True to show it again.
SHOW_LOCAL_LLMS = False


class AdaptiveTabWidget(QTabWidget):
    """A QTabWidget that adapts its size to the content of the current tab."""
    
    def sizeHint(self):
        """Calculate size hint based on the current tab's content."""
        w = self.currentWidget()
        if w is None:
            return super().sizeHint()
        tab_bar_h = self.tabBar().sizeHint().height()
        return QSize(w.sizeHint().width(), w.sizeHint().height() + tab_bar_h)

    def minimumSizeHint(self):
        """Calculate minimum size hint based on the current tab's content."""
        w = self.currentWidget()
        if w is None:
            return super().minimumSizeHint()
        tab_bar_h = self.tabBar().minimumSizeHint().height()
        return QSize(w.minimumSizeHint().width(), w.minimumSizeHint().height() + tab_bar_h)


class DockWidget(QDockWidget):
    """Main dock widget for the Kermit GeoAssistant plugin, containing tabs for different connection types and their respective chat interfaces."""
    closed = pyqtSignal()

    def __init__(self, iface, parent=None):
        """Initialize the dock widget."""
        super().__init__("Kermit GeoAssistant", parent)
        self.iface = iface
        self.setObjectName("Kermit_GeoAssistant_Dock")
        self.tab_widgets = [] 

        self.setup_ui()

    def setup_ui(self):
        """Set up the dock widget UI"""
        self.load_stylesheet()

        # Main widget
        main_widget = QWidget()
        self.setWidget(main_widget)

        # Collapsible group wrapping tabs + connection settings
        connection_group = QgsCollapsibleGroupBox(text("connection_settings"))
        connection_group.setCollapsed(False)
        self.connection_group = connection_group

        # Adaptive tab widget that resizes based on content, containing connection settings for each tab
        self.tabs = AdaptiveTabWidget()
        self.tabs.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        self.tabs.tabBar().setDocumentMode(True)
        self.tabs.tabBar().setExpanding(True)

        # Chat area below, outside the collapsible group
        self.chat_stack = QStackedWidget()
        self.chat_stack.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # One tab per mode; with a single tab the tab bar is hidden
        self._add_tab(title="Kermit")
        if SHOW_LOCAL_LLMS:
            self._add_tab(title="Local LLMs")
        self.tabs.tabBar().setVisible(self.tabs.count() > 1)
        self.tabs.currentChanged.connect(self._on_tab_changed)
        self.tab_index = 0

        # Layout for connection group
        group_layout = QVBoxLayout()
        group_layout.addWidget(self.tabs)
        connection_group.setLayout(group_layout)
        margins = group_layout.contentsMargins()  # the style's margins; the side margins are dropped
        group_layout.setContentsMargins(0, margins.top(), 0, margins.bottom())

        # Layout for main widget
        main_layout = QVBoxLayout(main_widget)
        main_layout.addWidget(connection_group, 0) # connection group takes minimum space needed
        main_layout.addWidget(self.chat_stack, 1) # chat takes remaining space
        main_layout.setContentsMargins(2, 2, 2, 2)  # space around the settings and the chat
        main_layout.setSpacing(0)

    def _add_tab(self, title):
        """Create a tab with its own connection + chat widgets"""
        if title == "Local LLMs":
            mcp_controller = McpControllerTcp(self.iface, parent=self)
            chat_controller = ChatController(transport_type='http', parent=self)
            conn_widget = ConnWidgetTcp(mcp_controller, chat_controller, parent=self)
            chat_widget = ChatWidget(chat_controller, parent=self)
            mcp_controller.disconnected.connect(chat_widget.clear_chat)
        else:
            mcp_controller = McpControllerWs(self.iface, parent=self)
            chat_controller = ChatController(transport_type='ws', parent=self)
            conn_widget = ConnWidgetWs(mcp_controller, chat_controller, parent=self)
            chat_widget = ChatWidget(chat_controller, parent=self)

        # The settings fold away when the connection is up and open again when it is down
        index = self.tabs.count()
        mcp_controller.connected.connect(lambda *_, i=index: self._set_settings_collapsed(i, True))
        mcp_controller.disconnected.connect(lambda *_, i=index: self._set_settings_collapsed(i, False))
        if hasattr(mcp_controller, "error"):
            mcp_controller.error.connect(lambda *_, i=index: self._set_settings_collapsed(i, False))

        # Set size policies to ensure proper resizing behavior
        conn_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        chat_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # Create a container widget for the tab content (connection settings) and add the connection widget to it
        tab = QWidget()
        tab.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)

        # Layout for the tab content, containing the connection widget
        layout = QVBoxLayout(tab)
        layout.addWidget(conn_widget)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        # Add tab and chat to their respective stacks
        self.tabs.addTab(tab, title)
        self.chat_stack.addWidget(chat_widget)  # index matches tab index
        self.tab_widgets.append({"connection": conn_widget, "chat": chat_widget})

    def _set_settings_collapsed(self, tab_index, collapsed):
        """Fold or open the connection settings when the connection of the shown tab changes."""
        if tab_index == self.tabs.currentIndex():
            self.connection_group.setCollapsed(collapsed)

    def _on_tab_changed(self, new_index):
        """Handle tab change: stop old connection and clear old chat when switching tabs"""
        old_index = self.tab_index
        if old_index != new_index:
            old = self.tab_widgets[old_index]
            old["connection"].disconnect()
            old["chat"].clear_chat()
            old["chat"].controller.close()
        self.tab_index = new_index
        self.chat_stack.setCurrentIndex(new_index)
        self.tabs.updateGeometry()

    def current_tab_widgets(self):
        """Return widgets of the currently active tab"""
        index = self.tabs.currentIndex()
        return self.tab_widgets[index]

    def disconnect(self):
        """Stop connection of active tab only"""
        current = self.current_tab_widgets()
        current["connection"].disconnect()

    def load_stylesheet(self):
        """Load QSS stylesheet for the dock widget"""
        qss_path = os.path.join(os.path.dirname(__file__), "styles.qss")
        with open(qss_path, "r") as f:
            self.setStyleSheet(f.read())

    def closeEvent(self, event):
        """Handle dock widget close event"""
        if self.tab_widgets:
            self.disconnect()

        self.closed.emit()
        super().closeEvent(event)
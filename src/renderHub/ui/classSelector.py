"""
ClassSelectorDialog - A PySide6 dialog for selecting Nuke node classes with autocomplete.

This module provides a dialog that allows users to select a Nuke node class from
the available node types, with intelligent autocomplete and validation.
"""

from PySide6 import QtWidgets, QtCore
import nuke


class SmartCompleterProxyModel(QtCore.QSortFilterProxyModel):
    """
    Custom proxy model for QCompleter that sorts results by match quality.

    Sorting priority:
    1. Exact matches (case-insensitive)
    2. Starts with the pattern (case-insensitive)
    3. Contains the pattern (case-insensitive)
    4. Alphabetically within each category
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._filter_pattern = ""
        self.setFilterCaseSensitivity(QtCore.Qt.CaseInsensitive)
        self.setSortCaseSensitivity(QtCore.Qt.CaseInsensitive)

    def set_filter_pattern(self, pattern):
        """Set the current filter pattern for smart sorting."""
        self._filter_pattern = pattern.lower()
        self.invalidate()

    def lessThan(self, left, right):
        """
        Custom comparison for sorting completion results.

        Returns True if left item should come before right item.
        """
        if not self._filter_pattern:
            # No filter, use alphabetical sorting
            return super().lessThan(left, right)

        left_text = self.sourceModel().data(left, QtCore.Qt.DisplayRole).lower()
        right_text = self.sourceModel().data(right, QtCore.Qt.DisplayRole).lower()

        # Calculate match priority (lower is better)
        left_priority = self._get_match_priority(left_text)
        right_priority = self._get_match_priority(right_text)

        # Compare priorities
        if left_priority != right_priority:
            return left_priority < right_priority

        # Same priority, sort alphabetically
        return left_text < right_text

    def _get_match_priority(self, text):
        """
        Get the match priority for a text string.

        Returns:
            0: Exact match
            1: Starts with pattern
            2: Contains pattern
            3: No match
        """
        if text == self._filter_pattern:
            return 0  # Exact match
        elif text.startswith(self._filter_pattern):
            return 1  # Starts with
        elif self._filter_pattern in text:
            return 2  # Contains
        else:
            return 3  # No match


class ClassSelectorDialog(QtWidgets.QDialog):
    """
    Dialog for selecting a Nuke node class with autocomplete functionality.

    Features:
    - Autocomplete with all available Nuke node types
    - Case-insensitive matching
    - Substring filtering (matches anywhere in node name)
    - OK button enabled only when a valid node type is entered

    Usage:
        dialog = ClassSelectorDialog()
        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            node_class = dialog.get_selected_class()
            if node_class:
                # Use the selected node class
                print(f"Selected: {node_class}")
    """

    def __init__(self, parent=None):
        """
        Initialize the ClassSelectorDialog.

        Args:
            parent: Optional parent widget
        """
        super().__init__(parent)

        # Instance variables
        self._selected_class = None
        self._node_types = []
        self._node_types_lower = {}  # Lowercase lookup for O(1) validation
        self._line_edit = None
        self._ok_button = None
        self._cancel_button = None
        self._completer = None
        self._proxy_model = None

        # Load node types from Nuke
        self._load_node_types()

        # Setup UI
        self._init_ui()

        # Set initial focus to line edit
        self._line_edit.setFocus()

    def _load_node_types(self):
        """
        Load and sort node types from Nuke.

        Fetches all available node types using nuke.nodeTypes(force_plugin_load=True),
        sorts them alphabetically, and creates a lowercase lookup dictionary for
        efficient validation.
        """
        # Fetch all node types from Nuke (returns a list)
        node_types_list = nuke.nodeTypes(force_plugin_load=True)

        # Sort alphabetically for better UX
        self._node_types = sorted(node_types_list)

        # Create lowercase lookup dictionary for O(1) validation
        # Maps lowercase version to correctly-cased version
        self._node_types_lower = {nt.lower(): nt for nt in self._node_types}

    def _init_ui(self):
        """
        Initialize and setup the user interface.

        Creates all widgets, layouts, and connections for the dialog.
        """
        # Set dialog properties
        self.setWindowTitle("Select Node Class")
        self.setModal(True)
        self.setMinimumSize(400, 120)

        # Create main layout
        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)

        # Create label
        label = QtWidgets.QLabel("Select Node Class:")
        main_layout.addWidget(label)

        # Create line edit with placeholder
        self._line_edit = QtWidgets.QLineEdit()
        self._line_edit.setPlaceholderText("Start typing to search node types...")
        main_layout.addWidget(self._line_edit)

        # Setup autocomplete
        self._setup_completer()

        # Create button layout
        button_layout = QtWidgets.QHBoxLayout()
        button_layout.setSpacing(10)

        # Add spacer to push buttons to the right
        spacer = QtWidgets.QSpacerItem(40, 20, QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Minimum)
        button_layout.addItem(spacer)

        # Create Cancel button
        self._cancel_button = QtWidgets.QPushButton("Cancel")
        button_layout.addWidget(self._cancel_button)

        # Create OK button
        self._ok_button = QtWidgets.QPushButton("OK")
        self._ok_button.setDefault(True)
        self._ok_button.setEnabled(False)  # Initially disabled
        button_layout.addWidget(self._ok_button)

        # Add button layout to main layout
        main_layout.addLayout(button_layout)

        # Connect signals
        self._line_edit.textChanged.connect(self._validate_input)
        self._ok_button.clicked.connect(self._on_ok_clicked)
        self._cancel_button.clicked.connect(self._on_cancel_clicked)

        # Connect Enter key in line edit to OK button
        self._line_edit.returnPressed.connect(self._on_return_pressed)

    def _setup_completer(self):
        """
        Setup QCompleter for autocomplete functionality with smart sorting.

        Configures the completer with:
        - Case-insensitive matching
        - Popup completion mode
        - Substring filtering (matches anywhere in the string)
        - Smart sorting (exact matches and "starts with" matches first)
        - Maximum 15 visible items in dropdown
        """
        # Create string list model with node types
        string_model = QtCore.QStringListModel(self._node_types, self)

        # Create smart proxy model for intelligent sorting
        self._proxy_model = SmartCompleterProxyModel(self)
        self._proxy_model.setSourceModel(string_model)

        # Create completer with proxy model
        self._completer = QtWidgets.QCompleter(self._proxy_model, self)

        # Configure completer properties
        self._completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
        self._completer.setCompletionMode(QtWidgets.QCompleter.PopupCompletion)
        self._completer.setFilterMode(QtCore.Qt.MatchContains)
        self._completer.setMaxVisibleItems(15)

        # Attach completer to line edit
        self._line_edit.setCompleter(self._completer)

    def _validate_input(self, text):
        """
        Validate the input text and enable/disable OK button.

        The OK button is enabled only when the input text exactly matches
        a valid node type (case-insensitive). Also updates the smart sorting
        proxy model with the current filter pattern.

        Args:
            text: The current text in the line edit
        """
        # Update proxy model filter pattern for smart sorting
        if self._proxy_model:
            self._proxy_model.set_filter_pattern(text)

        # Check if text matches a valid node type (case-insensitive)
        is_valid = text.lower() in self._node_types_lower

        # Enable/disable OK button based on validation
        self._ok_button.setEnabled(is_valid)

        # Optional: Visual feedback for invalid input
        if text and not is_valid:
            # Red border for invalid input
            self._line_edit.setStyleSheet("QLineEdit { border: 1px solid #ff6b6b; }")
        else:
            # Default style
            self._line_edit.setStyleSheet("")

    def _on_return_pressed(self):
        """
        Handle Enter key press in line edit.

        Triggers OK button if input is valid.
        """
        if self._ok_button.isEnabled():
            self._on_ok_clicked()

    def _on_ok_clicked(self):
        """
        Handle OK button click.

        Stores the correctly-cased node class name and accepts the dialog.
        """
        text = self._line_edit.text()

        # Get the correctly-cased version from the lookup dictionary
        self._selected_class = self._node_types_lower.get(text.lower(), text)

        # Accept the dialog
        self.accept()

    def _on_cancel_clicked(self):
        """
        Handle Cancel button click.

        Sets selected class to None and rejects the dialog.
        """
        self._selected_class = None

        # Reject the dialog
        self.reject()

    def get_selected_class(self):
        """
        Get the selected node class name.

        Returns:
            str or None: The selected node class name with correct casing,
                        or None if the dialog was cancelled
        """
        return self._selected_class


def show_class_selector(parent=None):
    """
    Convenience function to show the class selector dialog.

    Args:
        parent: Optional parent widget

    Returns:
        str or None: The selected node class name, or None if cancelled

    Example:
        node_class = show_class_selector()
        if node_class:
            print(f"Selected: {node_class}")
    """
    dialog = ClassSelectorDialog(parent)
    if dialog.exec_() == QtWidgets.QDialog.Accepted:
        return dialog.get_selected_class()
    return None

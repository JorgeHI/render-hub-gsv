import nuke
from PySide6 import QtWidgets
from renderHub.ui.classSelector import ClassSelectorDialog


def on_create_callback():
    """
    Callback function triggered when an RH_Node is created.

    Shows the ClassSelectorDialog to let the user choose a node type,
    then converts the RH_Node to that type.
    """
    rh = nuke.thisNode()
    if not nuke.env['gui'] or not rh['newNode'].value():
        return
    # Show class selector dialog
    dialog = ClassSelectorDialog()
    if dialog.exec_() != QtWidgets.QDialog.Accepted:
        return
    node_class = dialog.get_selected_class()
    if not node_class:
        return
    # TODO: Implement node creation/conversion logic
    # This will be implemented in future iterations
    # For now, just print the selected class
    print(f"Selected node class: {node_class}")

    # Reset the newNode flag
    rh['newNode'].setValue(False)
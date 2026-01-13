import nuke
from PySide6 import QtWidgets
from renderHub.ui.classSelector import ClassSelectorDialog
from renderHub.build import build_rh_node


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

    # Build the RH_Node with the selected node class
    try:
        build_rh_node(rh, node_class)
        print(f"Successfully built RH_{node_class}")
    except Exception as e:
        nuke.message(f"Error building RH_Node: {str(e)}")
        print(f"Error building RH_Node with class '{node_class}': {str(e)}")

    # Reset the newNode flag
    rh['newNode'].setValue(False)
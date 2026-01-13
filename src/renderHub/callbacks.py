import nuke
from PySide6 import QtWidgets
from renderHub.ui.classSelector import ClassSelectorDialog
from renderHub.build import build_rh_node
from renderHub.logger import getLogger

# Initialize logger for this module
logger = getLogger(__name__)


def on_create_callback():
    """
    Callback function triggered when an RH_Node is created.

    Shows the ClassSelectorDialog to let the user choose a node type,
    then converts the RH_Node to that type.
    """
    rh = nuke.thisNode()
    if not nuke.env['gui'] or not rh['newNode'].value():
        return

    logger.debug(f"RH_Node creation callback triggered for node: {rh.name()}")

    # Show class selector dialog
    logger.debug("Opening ClassSelectorDialog")
    dialog = ClassSelectorDialog()
    if dialog.exec_() != QtWidgets.QDialog.Accepted:
        logger.debug("ClassSelectorDialog cancelled by user")
        return

    node_class = dialog.get_selected_class()
    if not node_class:
        logger.warning("No node class selected from dialog")
        return

    logger.info(f"Building RH_{node_class} from node: {rh.name()}")

    # Build the RH_Node with the selected node class
    try:
        build_rh_node(rh, node_class)
        logger.info(f"Successfully built RH_{node_class}")
    except Exception as e:
        error_msg = f"Error building RH_Node: {str(e)}"
        logger.error(error_msg, exc_info=True)
        nuke.message(error_msg)

    # Reset the newNode flag
    rh['newNode'].setValue(False)
    logger.debug("newNode flag reset")
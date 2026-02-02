import nuke
import os

# Get the path to the nodes directory
NODES_DIR = os.path.join(os.path.dirname(__file__), '..', 'nodes')


def create_rh_node():
    """Create an RH_Node by loading the node template."""
    node_path = os.path.join(NODES_DIR, 'RH_Node.nk')
    nuke.nodePaste(node_path)


def create_rh_switch():
    """Create an RH_Switch by loading the node template."""
    node_path = os.path.join(NODES_DIR, 'RH_Switch.nk')
    nuke.nodePaste(node_path)


# Create RenderHub menu in Nodes menu
nodes_menu = nuke.menu('Nodes')
render_hub_menu = nodes_menu.addMenu('RenderHub', icon='')

# Add RH_Node
render_hub_menu.addCommand(
    'RH_Node',
    create_rh_node,
    tooltip='Create a dynamic RenderHub node that converts to any Nuke node type'
)

# Add RH_Switch
render_hub_menu.addCommand(
    'RH_Switch',
    create_rh_switch,
    tooltip='Create a switch node that automatically responds to work/render mode changes'
)

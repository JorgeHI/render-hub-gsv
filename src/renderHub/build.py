"""
RenderHub Build Module

This module handles the creation and conversion of RH_Node groups,
populating them with work and render versions of target node classes.
"""

import nuke
from renderHub.logger import getLogger
from renderHub.node_inputs import get_node_inputs

# Initialize logger for this module
logger = getLogger(__name__)


def build_rh_node(group_node, node_class):
    """
    Build/convert an RH_Node group to contain work and render versions of the target node class.

    Process:
    1. Creates two instances of the target node class (work and render versions)
    2. Connects them to VariableSwitch (work to input 0, render to input 1)
    3. Gets node info from one of the created nodes (max_inputs, min_inputs, optional_input_start, color)
    4. Creates Input nodes matching the target node's inputs (including optional inputs)
       - Optional inputs (index >= optional_input_start) appear on the right side
       - Required inputs (index < optional_input_start) appear on the left/bottom
    5. Connects each Input to both work and render nodes
    6. Updates group color to match target node class
    7. Renames group to RH_{nodeClass}

    Note: The Group's minInputs(), maxInputs(), and optionalInput() properties are
    automatically configured by Nuke based on the Input nodes created inside.
    These are read-only properties with no setter methods in the Python API.

    Args:
        group_node: The RH_Node group to populate
        node_class: Target node class name (e.g., 'Blur', 'Grade', 'Transform')

    Raises:
        RuntimeError: If VariableSwitch is not found in group or build fails
    """
    logger.info(f"Starting build process for {node_class}")

    # Operate inside the group context
    with group_node:
        logger.debug(f"Entering group context: {group_node.name()}")

        # Step 1: Create work version of target node
        logger.debug(f"Creating work node: {node_class}_work")
        work_node = nuke.createNode(node_class, inpanel=False)
        work_node.setName(f"{node_class}_work")

        # Step 1: Create render version of target node
        logger.debug(f"Creating render node: {node_class}_render")
        render_node = nuke.createNode(node_class, inpanel=False)
        render_node.setName(f"{node_class}_render")

        # Step 2: Get VariableSwitch node (should already exist in group)
        logger.debug("Looking for VariableSwitch node")
        variable_switch = nuke.toNode('VariableSwitch')
        if not variable_switch:
            error_msg = "VariableSwitch node not found in RH_Node group"
            logger.error(error_msg)
            raise RuntimeError(f"{error_msg}. Ensure the group template includes a VariableSwitch node.")

        # Step 2: Connect work to input 0, render to input 1 of VariableSwitch
        logger.debug("Connecting nodes to VariableSwitch")
        variable_switch.setInput(0, work_node)
        variable_switch.setInput(1, render_node)
        logger.debug("VariableSwitch connections completed")

        # Step 3: Get node info from the work node
        logger.debug(f"Inspecting {node_class} node properties")
        max_inputs = work_node.maxInputs()
        min_inputs = work_node.minInputs()
        optional_input_start = work_node.optionalInput()
        node_color = work_node['tile_color'].value()
        logger.debug(f"Node info: max_inputs={max_inputs}, min_inputs={min_inputs}, optional_start={optional_input_start}")
        logger.debug(f"  Inputs 0-{optional_input_start-1} are required (left side)")
        logger.debug(f"  Inputs {optional_input_start}+ are optional (right side)")

        # Generate input names from registry or fallback to numbered
        registered_inputs = get_node_inputs(node_class)

        if registered_inputs:
            logger.debug(f"Found {len(registered_inputs)} registered inputs for {node_class}")
            # Use registered input information
            input_names = []
            for i in range(max_inputs):
                if i < len(registered_inputs):
                    input_info = registered_inputs[i]
                    input_name = input_info['name']

                    # Check if this is an unnamed input (numeric string)
                    if input_name.isdigit():
                        # Unnamed input, use fallback naming
                        input_names.append(f'input{i}')
                        logger.debug(f"Input {i} is unnamed in docs, using fallback: input{i}")
                    else:
                        # Named input, use registered name
                        input_names.append(input_name)
                        optional_marker = ' (optional)' if input_info['optional'] else ''
                        logger.debug(f"Input {i}: {input_name}{optional_marker}")
                else:
                    # More inputs than registered, fallback to numbered
                    input_names.append(f'input{i}')
                    logger.debug(f"Input {i} not in registry, using fallback name: input{i}")
        else:
            # No registered inputs, use numbered naming
            logger.debug(f"No registered inputs for {node_class}, using numbered naming")
            input_names = [f'input{i}' for i in range(max_inputs)]

        # Step 4: Create Input nodes matching the target node's inputs
        # Note: The Group's minimum/maximum inputs are automatically determined
        # by the Input nodes created inside. Nuke has no setter methods for these
        # properties on Groups in the Python API.
        #
        # Optional inputs (index >= optional_input_start) will automatically be
        # drawn on the right side of the Group node, while required inputs
        # (index < optional_input_start) appear on the left/bottom.
        logger.debug(f"Creating {len(input_names)} Input nodes")
        input_nodes = []
        for i, input_name in enumerate(input_names):
            # Create Input node
            input_node = nuke.nodes.Input()
            input_node.setName(input_name)

            # Set the input index/number (hidden knob that determines input order)
            if 'number' in input_node.knobs():
                input_node['number'].setValue(i)

            input_nodes.append(input_node)

            # Log whether this input is optional
            is_optional = i >= optional_input_start
            optional_marker = ' (optional - right side)' if is_optional else ' (required - left side)'
            logger.debug(f"  Created Input {i}: {input_name}{optional_marker}")

        # Step 5: Connect each Input to both work and render nodes
        logger.debug(f"Connecting {len(input_nodes)} inputs to work and render nodes")
        for i, input_node in enumerate(input_nodes):
            work_node.setInput(i, input_node)
            render_node.setInput(i, input_node)
        logger.debug("Input connections completed")

    # Step 6: Update group properties (outside 'with' context)
    logger.debug("Updating group properties")

    # Note: The Group's minInputs(), maxInputs(), and optionalInput() are now
    # automatically configured by Nuke based on the Input nodes created inside.
    # These properties are read-only and cannot be set via Python API.
    logger.debug(f"Group now has {group_node.maxInputs()} inputs (min: {group_node.minInputs()}, optional from: {group_node.optionalInput()})")

    # Set node color to match target node class
    if 'tile_color' in group_node.knobs():
        group_node['tile_color'].setValue(node_color)
        logger.debug(f"Set group color to match {node_class}")

    # Set group name
    new_name = f"RH_{node_class}"
    group_node.setName(new_name)
    logger.info(f"Build completed: {new_name}")

    # TODO: Build knob linking between group knobs and internal node knobs
    # This will allow users to control work/render node parameters from the group interface
    logger.debug("TODO: Implement knob linking")

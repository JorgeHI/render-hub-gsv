"""
RenderHub Build Module

This module handles the creation and conversion of RH_Node groups,
populating them with work and render versions of target node classes.
"""

import nuke


def build_rh_node(group_node, node_class):
    """
    Build/convert an RH_Node group to contain work and render versions of the target node class.

    Process:
    1. Creates two instances of the target node class (work and render versions)
    2. Connects them to VariableSwitch (work to input 0, render to input 1)
    3. Gets node info from one of the created nodes
    4. Creates Input nodes matching the target node's inputs (including optional)
    5. Connects each Input to both work and render nodes
    6. Updates group color to match target node class
    7. Renames group to RH_{nodeClass}

    Args:
        group_node: The RH_Node group to populate
        node_class: Target node class name (e.g., 'Blur', 'Grade', 'Transform')

    Raises:
        RuntimeError: If VariableSwitch is not found in group or build fails
    """
    # Operate inside the group context
    with group_node:
        # Step 1: Create work version of target node
        work_node = nuke.createNode(node_class, inpanel=False)
        work_node.setName(f"{node_class}_work")

        # Step 1: Create render version of target node
        render_node = nuke.createNode(node_class, inpanel=False)
        render_node.setName(f"{node_class}_render")

        # Step 2: Get VariableSwitch node (should already exist in group)
        variable_switch = nuke.toNode('VariableSwitch')
        if not variable_switch:
            raise RuntimeError("VariableSwitch node not found in RH_Node group. "
                             "Ensure the group template includes a VariableSwitch node.")

        # Step 2: Connect work to input 0, render to input 1 of VariableSwitch
        variable_switch.setInput(0, work_node)
        variable_switch.setInput(1, render_node)

        # Step 3: Get node info from the work node
        max_inputs = work_node.maxInputs()
        min_inputs = work_node.minInputs()
        optional_input_start = work_node.optionalInput()
        node_color = work_node['tile_color'].value()

        # Generate input names
        # Note: Nuke doesn't expose input label names through Python API
        # We create descriptive names based on input position and type (required/optional)
        input_names = []
        for i in range(max_inputs):
            if i < min_inputs:
                # Required input
                if i == 0:
                    input_names.append('img')
                elif i == 1:
                    input_names.append('mask')
                else:
                    input_names.append(f'input{i}')
            else:
                # Optional input (starts at optionalInput index)
                input_names.append(f'optional{i - optional_input_start}')

        # Step 4: Create Input nodes matching the target node's inputs
        input_nodes = []
        for i, input_name in enumerate(input_names):
            # Create Input node
            input_node = nuke.nodes.Input()
            input_node.setName(input_name)

            # Set the input index/number
            if 'number' in input_node.knobs():
                input_node['number'].setValue(i)

            input_nodes.append(input_node)

        # Step 5: Connect each Input to both work and render nodes
        for i, input_node in enumerate(input_nodes):
            work_node.setInput(i, input_node)
            render_node.setInput(i, input_node)

    # Step 6: Update group properties (outside 'with' context)
    # Set node color to match target node class
    if 'tile_color' in group_node.knobs():
        group_node['tile_color'].setValue(node_color)

    # Set group name
    group_node.setName(f"RH_{node_class}")

    # TODO: Build knob linking between group knobs and internal node knobs
    # This will allow users to control work/render node parameters from the group interface

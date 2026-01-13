#!/usr/bin/env python3
"""
Script to scan Nuke documentation and extract input names for each node type.
Generates a constants file with node input mappings.

Filters out unnamed inputs and detects optional inputs from documentation.
"""

import os
import re
from pathlib import Path
from bs4 import BeautifulSoup


def extract_inputs_from_html(html_path):
    """
    Extract ALL input information from a node documentation HTML file by parsing tables.

    For unnamed inputs, stores the index number instead of filtering them out.

    Args:
        html_path: Path to the HTML file

    Returns:
        tuple: (node_name, list of input dicts with 'name', 'optional', and 'index' keys)
    """
    try:
        with open(html_path, 'r', encoding='utf-8') as f:
            content = f.read()

        soup = BeautifulSoup(content, 'html.parser')

        # Get node name from title or filename
        title_tag = soup.find('title')
        if title_tag:
            node_name = title_tag.text.strip()
        else:
            node_name = html_path.stem.capitalize()

        # Find all tables
        inputs = []
        input_index = 0
        tables = soup.find_all('table')

        for table in tables:
            # Check if this is an inputs table (has "Connection" or "Input" in headers)
            headers = table.find_all(['th', 'td'], class_=re.compile('Head'))
            header_text = ' '.join([h.text.strip() for h in headers]).lower()

            if 'connection' in header_text or 'input' in header_text:
                # This is likely an inputs table
                # Find all body rows
                body_rows = table.find_all('tr', class_=re.compile('Body'))

                for row in body_rows:
                    cells = row.find_all('td')
                    if len(cells) >= 2:
                        # Get the input name and description
                        input_name = None
                        row_description = ' '.join([c.get_text(strip=True) for c in cells]).lower()

                        # First cell often has "Input" type
                        # Second cell or first cell has the actual name
                        for i, cell in enumerate(cells[:2]):
                            cell_text = cell.get_text(strip=True)
                            # Common input names to look for
                            if cell_text and cell_text not in ['Input', 'Optional', 'Connection Type', 'Function']:
                                # Check if it's a valid input name (short, alphanumeric)
                                if len(cell_text) <= 20 and not cell_text.startswith('The ') and not cell_text.startswith('An '):
                                    # This might be an input name
                                    if re.match(r'^[A-Za-z][A-Za-z0-9_-]*$', cell_text):
                                        input_name = cell_text
                                        break

                        # Check if this input is optional
                        is_optional = 'optional' in row_description or 'Optional' in ' '.join([c.get_text(strip=True) for c in cells])

                        # Store ALL inputs (even unnamed ones)
                        if input_name:
                            # Named input
                            if input_name.lower() == 'unnamed':
                                # Treat "unnamed" as unnamed, store index
                                inputs.append({
                                    'name': str(input_index),
                                    'optional': is_optional,
                                    'index': input_index
                                })
                            else:
                                # Regular named input
                                inputs.append({
                                    'name': input_name,
                                    'optional': is_optional,
                                    'index': input_index
                                })
                            input_index += 1

        # Remove duplicates while preserving order
        seen = set()
        unique_inputs = []
        for inp in inputs:
            key = (inp['name'].lower(), inp['index'])
            if key not in seen:
                seen.add(key)
                unique_inputs.append(inp)

        return (node_name, unique_inputs)

    except Exception as e:
        print(f"Error processing {html_path}: {e}")
        return (html_path.stem.capitalize(), [])


def scan_documentation(doc_root):
    """
    Scan all Nuke documentation files and extract input information.

    Args:
        doc_root: Root directory of Nuke documentation

    Returns:
        dict: Dictionary mapping node names to ALL their inputs (including indexed unnamed)
    """
    node_inputs = {}
    doc_path = Path(doc_root)

    # Scan all category directories
    for category_dir in doc_path.iterdir():
        if category_dir.is_dir() and '_nodes' in category_dir.name:
            print(f"Scanning {category_dir.name}...")

            for html_file in category_dir.glob('*.html'):
                # Skip index/category pages
                if html_file.stem.endswith('_nodes') or html_file.stem == category_dir.name:
                    continue

                node_name, inputs = extract_inputs_from_html(html_file)

                # Store ALL inputs (including unnamed/indexed ones)
                if inputs:
                    node_inputs[node_name] = inputs
                    # Format for display
                    display_parts = []
                    for inp in inputs:
                        # Check if name is numeric (unnamed input)
                        is_numeric = inp['name'].isdigit()
                        prefix = '#' if is_numeric else ''
                        suffix = '*' if inp['optional'] else ''
                        display_parts.append(f"{prefix}{inp['name']}{suffix}")
                    display = ', '.join(display_parts)
                    print(f"  {node_name}: [{display}]")

    return node_inputs


def generate_constants_file(node_inputs, output_path):
    """
    Generate a Python constants file with node input mappings.

    Args:
        node_inputs: Dictionary of node names to input dicts
        output_path: Path to write the constants file
    """
    with open(output_path, 'w') as f:
        f.write('"""\n')
        f.write('Node Input Name Constants\n\n')
        f.write('This file contains a registry of input names for Nuke nodes.\n')
        f.write('Generated by scanning Nuke 17 documentation.\n\n')
        f.write('ALL inputs are included:\n')
        f.write('- Named inputs (like A, B, mask) have their actual names\n')
        f.write('- Unnamed inputs are stored with their index number as string (e.g., "0", "1")\n')
        f.write('Input format: {"name": "input_name", "optional": True/False, "index": 0}\n')
        f.write('"""\n\n')

        f.write('# Node input name registry\n')
        f.write('# Format: "NodeClassName": [{"name": "input1", "optional": False, "index": 0}, ...]\n')
        f.write('# Note: Input order matches the connection index (0, 1, 2, ...)\n')
        f.write('#       optional=True means the input was marked as optional in docs\n')
        f.write('#       For unnamed inputs, name field contains the index as string (e.g., "0")\n\n')
        f.write('NODE_INPUTS = {\n')

        for node_name in sorted(node_inputs.keys()):
            inputs = node_inputs[node_name]
            # Format each input dict
            inputs_list = []
            for inp in inputs:
                inputs_list.append(f'{{"name": "{inp["name"]}", "optional": {inp["optional"]}, "index": {inp["index"]}}}')
            inputs_str = ', '.join(inputs_list)
            f.write(f'    "{node_name}": [{inputs_str}],\n')

        f.write('}\n\n\n')

        f.write('def get_node_inputs(node_class):\n')
        f.write('    """\n')
        f.write('    Get the input information for a node class.\n\n')
        f.write('    Args:\n')
        f.write('        node_class: The node class name (e.g., "Merge", "Keymix")\n\n')
        f.write('    Returns:\n')
        f.write('        list: List of input dicts with "name", "optional", and "index" keys,\n')
        f.write('              or None if not in registry\n\n')
        f.write('    Examples:\n')
        f.write('        >>> get_node_inputs("Merge")\n')
        f.write('        [{"name": "A", "optional": False, "index": 0},\n')
        f.write('         {"name": "B", "optional": False, "index": 1},\n')
        f.write('         {"name": "mask", "optional": True, "index": 2}]\n\n')
        f.write('        >>> get_node_inputs("Blur")\n')
        f.write('        [{"name": "0", "optional": False, "index": 0},\n')
        f.write('         {"name": "mask", "optional": True, "index": 1}]\n')
        f.write('        # Note: "0" indicates unnamed input at index 0\n\n')
        f.write('        >>> get_node_inputs("UnknownNode")\n')
        f.write('        None  # Not in registry, uses fallback naming\n')
        f.write('    """\n')
        f.write('    return NODE_INPUTS.get(node_class)\n')


if __name__ == '__main__':
    doc_root = '/Applications/Nuke17.0v1-Beta.4/Documentation/html/content/reference_guide'
    output_file = '../src/renderHub/node_inputs.py'

    print("Scanning Nuke documentation for input names...\n")
    print("Capturing ALL inputs (including unnamed with index numbers)...\n")

    node_inputs = scan_documentation(doc_root)

    print(f"\n\nFound {len(node_inputs)} nodes with input information")
    print(f"Generating constants file: {output_file}")

    generate_constants_file(node_inputs, output_file)

    print("\nDone!")
    print("\nLegend: # = unnamed/numeric input, * = optional input")

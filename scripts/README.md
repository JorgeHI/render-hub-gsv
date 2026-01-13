# RenderHUB GSV Scripts

This directory contains utility scripts for the RenderHUB GSV project.

## Setup

### Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

## Scripts

### scan_inputs.py

Scans Nuke documentation HTML files to extract input names for each node type.

**Purpose:** Generate a registry of node input names (`src/renderHub/node_inputs.py`) by parsing the official Nuke documentation tables.

**Features:**
- Filters out "unnamed" inputs (only registers nodes with actual named inputs)
- Detects optional inputs from documentation descriptions
- Marks optional inputs with `"optional": True` in the output

**Requirements:**
- Nuke installed at `/Applications/Nuke17.0v1-Beta.4/`
- Access to Nuke documentation HTML files

**Usage:**

```bash
source venv/bin/activate
python scan_inputs.py
```

**Output:**
- Generates `../src/renderHub/node_inputs.py` with a dictionary mapping node class names to their input information
- Example: `{"Merge": [{"name": "A", "optional": False}, {"name": "B", "optional": False}, {"name": "mask", "optional": True}]}`
- Only includes nodes with named inputs (excludes nodes with only "unnamed" inputs)

**How it works:**
1. Scans all `*_nodes` directories in Nuke documentation
2. Parses HTML tables looking for "Connection Name" or "Input" columns
3. Extracts input names (e.g., A, B, mask, cam, img) and filters out "unnamed"
4. Detects optional inputs by looking for "optional" keyword in row descriptions
5. Generates Python constants file with `NODE_INPUTS` dictionary
6. Includes helper function `get_node_inputs(node_class)` for easy lookup

## Updating Node Input Registry

If Nuke adds new nodes or changes input names in a new version:

1. Update the `doc_root` path in `scan_inputs.py` to point to the new Nuke version
2. Run the script to regenerate `node_inputs.py`
3. Review the changes (inputs filtered, optional flags added)
4. Commit the updated constants file

## Dependencies

See `requirements.txt`:
- `beautifulsoup4` - HTML parsing
- `lxml` - Fast HTML parser backend

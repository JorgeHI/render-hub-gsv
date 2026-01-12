# RenderHUB GSV - Claude Code Project Context

## Project Overview

**RenderHUB GSV** is an advanced toolset for Foundry Nuke that leverages the Global Script Variables (GSV) system to provide automatic work and render settings management. This is a modernized evolution of the original RenderHUB project.

## Project Structure

```
render-hub-gsv/
├── nuke/                    # Nuke integration layer
│   ├── init.py             # Nuke initialization script
│   └── menu.py             # Nuke menu integration
├── src/
│   └── renderHub/          # Main Python package
│       ├── __init__.py     # Package initialization
│       ├── callbacks.py    # Node callback functions
│       └── ui/             # User interface components
│           └── classSelector.py  # Node type selection dialog
├── LICENSE                 # MIT License
└── README.md              # Project documentation
```

## Core Concepts

### GSV System
The project uses Nuke's Global Script Variables (GSV) to inject environment-aware variables:
- `mode` - Execution context: "work" (interactive) or "render" (batch)
- `$gui` - Boolean indicating GUI vs command-line execution

### Custom Nodes

#### RH_Node
A dynamic node that can convert itself to any Nuke node type:
- On first creation, shows a dialog to select target node type
- Converts the group to the selected node
- Responds to GSV mode changes

#### RH_Switch
An intelligent switch node that automatically responds to work/render mode changes.

## Technical Stack

- **Language**: Python 3.7+
- **DCC**: Foundry Nuke 13.0+
- **Architecture**: Plugin-based with callback system
- **Integration**: GSV variables, Nuke Python API

## Installation Requirements

Users need to:
1. Add `nuke/` folder to `NUKE_PATH`
2. Add `src/` folder to `PYTHONPATH`
3. Restart Nuke

## Development Guidelines

### File Organization
- Keep Nuke-specific integration in `nuke/` folder
- Python logic and UI in `src/renderHub/`
- Callbacks handle node creation and updates
- UI components are separate from logic

### Naming Conventions
- Custom nodes prefixed with `RH_` (RH_Node, RH_Switch)
- Python modules use lowercase with underscores
- Follow PEP 8 for Python code

### Key Files to Know

- **`nuke/init.py`**: Initializes the plugin when Nuke starts
- **`nuke/menu.py`**: Adds menu items and node creation commands
- **`src/renderHub/callbacks.py`**: Contains node creation callbacks and GSV setup
- **`src/renderHub/ui/classSelector.py`**: Dialog for selecting node types

## Current Status

This project is in active development. The core GSV system and node framework are being implemented.

## Original Project Reference

This project builds upon concepts from the original RenderHUB:
- Repository: https://github.com/JorgeHI/RenderHUB
- Previous version used node groups without GSV
- New version modernizes with dynamic GSV integration

## Common Tasks

### Adding a New Custom Node
1. Create node definition in appropriate module
2. Add callback in `callbacks.py`
3. Register in `menu.py`
4. Implement GSV-aware behavior

### Modifying GSV Behavior
- Update variable injection in initialization
- Modify mode detection logic
- Update node callbacks to respond to variables

### UI Development
- UI components go in `src/renderHub/ui/`
- Use Nuke's PySide2/Qt integration
- Keep UI separate from business logic

## Testing Approach

- Manual testing in Nuke GUI mode
- Batch render testing for render mode behavior
- Cross-version compatibility testing (Nuke 13+)

## Notes for Claude

- This is a Nuke plugin project - requires understanding of Nuke Python API
- GSV system is the core differentiator from the original RenderHUB
- Focus on non-destructive, pipeline-friendly approaches
- Maintain compatibility with standard Nuke workflows
- Consider both interactive (GUI) and batch (command-line) contexts

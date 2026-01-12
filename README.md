# RenderHUB GSV

![DCC](https://img.shields.io/badge/DCC-Nuke-yellow?logo=nuke)
![Python](https://img.shields.io/badge/Python-3.7+-blue?logo=python)
![GSV](https://img.shields.io/badge/GSV-Enabled-green)
![License](https://img.shields.io/badge/License-MIT-blue)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)

<p align="center">
  <img align="right" src="https://via.placeholder.com/400x300?text=RenderHUB+GSV" alt="RenderHUB GSV" width="50%">
</p>
  
**RenderHUB GSV** is an advanced tool set for [Foundry Nuke](https://www.foundry.com/products/nuke) that leverages the **GSV (Global Script Variables)** system to automatically manage work and render settings. This is a modernized evolution of the original [RenderHUB](https://github.com/JorgeHI/RenderHUB), built from the ground up to provide dynamic node behavior and intelligent context-aware rendering.

The system automatically adapts your Nuke script based on environment variables, making it seamless to switch between interactive work sessions and batch rendering without manual intervention.

<br clear="right"/>

## Features

- **GSV Integration** – Automatically injects environment variables like `mode` (work/render) and `$gui` into your Nuke scripts
- **Dynamic Node System** – Custom nodes that adapt their behavior based on context
- **RH_Node** – Universal node that can dynamically convert to any Nuke node type on creation via interactive dialog
- **RH_Switch** – Intelligent switch node that responds to work/render mode changes
- **Automatic Settings Management** – Seamlessly toggles between work and render configurations
- **Non-Destructive** – Maintains compatibility with standard Nuke workflows

## Installation

### Prerequisites

- Foundry Nuke 13.0+ (recommended)
- Python 3.7+

### Setup

1. Clone or download this repository:
   ```bash
   git clone https://github.com/JorgeHI/render-hub-gsv.git
   ```

2. Add the `nuke` folder to your Nuke plugin path:

   **Linux/macOS:**
   ```bash
   export NUKE_PATH="/path/to/render-hub-gsv/nuke:$NUKE_PATH"
   ```

   **Windows:**
   ```cmd
   set NUKE_PATH=C:\path\to\render-hub-gsv\nuke;%NUKE_PATH%
   ```

3. Add the `src` folder to your Python path:

   **Linux/macOS:**
   ```bash
   export PYTHONPATH="/path/to/render-hub-gsv/src:$PYTHONPATH"
   ```

   **Windows:**
   ```cmd
   set PYTHONPATH=C:\path\to\render-hub-gsv\src;%PYTHONPATH%
   ```

4. Restart Nuke

## Quick Start

### Using RH_Node

1. Add an **RH_Node** from the RenderHUB menu
2. On first creation, a dialog will appear allowing you to select any Nuke node type
3. The RH_Node will convert itself to the selected node type
4. Continue working as normal - the node will respond to GSV mode changes

### GSV Variables

RenderHUB GSV automatically sets the following variables in your script:

- **`mode`** – Current execution context (`work` or `render`)
- **`$gui`** – Boolean indicating if Nuke is running in GUI mode

These variables can be used in expressions throughout your script to create context-aware behavior.

## Usage

*Documentation in progress. More examples and use cases will be added soon.*

## Compatibility

| Nuke Version | Status |
|-------------|---------|
| 15.x        | ✅ Tested |
| 14.x        | ✅ Tested |
| 13.x        | ⚠️ Compatible |
| 12.x and below | ❌ Not supported |

## Development Status

This project is currently in active development. Features and API may change between versions.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**Jorge Hernández**

- GitHub: [@JorgeHI](https://github.com/JorgeHI)
- Original RenderHUB: [github.com/JorgeHI/RenderHUB](https://github.com/JorgeHI/RenderHUB)

## Acknowledgments

Built upon concepts from the original RenderHUB project, enhanced with GSV integration for modern VFX pipelines.

---

<p align="center">
  Made with ❤️ for the VFX Community
</p>

"""
RenderHub - GSV-based tool set for Nuke

A modern evolution of RenderHUB that leverages Global Script Variables (GSV)
to automatically manage work and render settings in Foundry Nuke.
"""

from renderHub.logger import getLogger, setLogLevel, getLogLevel

# Package version
__version__ = "0.1.0"

# Initialize package logger
logger = getLogger(__name__)
logger.info(f"RenderHub v{__version__} initialized")

# Export public API
__all__ = [
    'getLogger',
    'setLogLevel',
    'getLogLevel',
]

"""
RenderHub Logging Module

Custom logging system for RenderHub that outputs to both console and Nuke's Script Editor.
Based on NkScriptEditor logging design.
"""

import logging
import os


# Default logging level (can be overridden with environment variable)
DEFAULT_LOG_LEVEL = logging.INFO

# Read log level from environment variable if set
_env_level = os.environ.get('RENDERHUB_LOG_LEVEL', '').upper()
if _env_level in ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'):
    LOGGING_LEVEL = getattr(logging, _env_level)
else:
    LOGGING_LEVEL = DEFAULT_LOG_LEVEL


class NukeHandler(logging.Handler):
    """
    Custom logging handler that outputs log messages to Nuke's Script Editor.

    This handler ensures that log messages appear in Nuke's built-in Script Editor
    panel, making it easy for artists to see debug information and errors.
    """

    def emit(self, record):
        """
        Emit a log record by formatting it and printing to stdout.

        Args:
            record: LogRecord instance containing the log message and metadata
        """
        try:
            msg = self.format(record)
            print(msg)
        except Exception:
            # Silently fail if there's an issue emitting the log
            # (prevents logging errors from breaking the application)
            pass


def getLogger(module_name):
    """
    Creates and configures a logger instance for the given module.

    The logger is configured with:
    - Dual output: Console (StreamHandler) and Nuke Script Editor (NukeHandler)
    - Timestamp formatting: HH:MM:SS
    - Module tracking: Each message includes the module name
    - Configurable level: Uses LOGGING_LEVEL constant

    Args:
        module_name (str): Name of the module requesting the logger (usually __name__)

    Returns:
        logging.Logger: Configured logger instance

    Examples:
        >>> logger = getLogger(__name__)
        >>> logger.info("RH_Node created successfully")
        12:34:56 - INFO:RH:renderHub.callbacks: RH_Node created successfully

        >>> logger.debug("Processing node class: Blur")
        12:34:56 - DEBUG:RH:renderHub.build: Processing node class: Blur

        >>> logger.error("Failed to build RH_Node")
        12:34:56 - ERROR:RH:renderHub.callbacks: Failed to build RH_Node
    """
    logger = logging.getLogger(module_name)
    logger.setLevel(LOGGING_LEVEL)
    logger.propagate = False

    # Clear any existing handlers to avoid duplicates
    logger.handlers = []

    # Console handler (outputs to terminal/console)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(LOGGING_LEVEL)

    # Formatter configuration
    # Format: TIMESTAMP - LEVEL:RH:MODULE: MESSAGE
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s:RH:%(name)s: %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # Nuke handler (outputs to Nuke's Script Editor)
    nuke_handler = NukeHandler()
    nuke_handler.setLevel(LOGGING_LEVEL)
    nuke_handler.setFormatter(formatter)
    logger.addHandler(nuke_handler)

    return logger


def setLogLevel(level):
    """
    Set the global logging level for all RenderHub loggers.

    Args:
        level (int or str): Logging level (e.g., logging.DEBUG, "DEBUG", "INFO")

    Examples:
        >>> setLogLevel(logging.DEBUG)
        >>> setLogLevel("DEBUG")
        >>> setLogLevel("WARNING")
    """
    global LOGGING_LEVEL

    if isinstance(level, str):
        level = level.upper()
        if level in ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'):
            LOGGING_LEVEL = getattr(logging, level)
        else:
            raise ValueError(f"Invalid log level: {level}")
    elif isinstance(level, int):
        LOGGING_LEVEL = level
    else:
        raise TypeError(f"Log level must be int or str, got {type(level)}")

    # Update all existing RenderHub loggers
    for name, logger in logging.Logger.manager.loggerDict.items():
        if isinstance(logger, logging.Logger) and name.startswith('renderHub'):
            logger.setLevel(LOGGING_LEVEL)
            for handler in logger.handlers:
                handler.setLevel(LOGGING_LEVEL)


def getLogLevel():
    """
    Get the current global logging level.

    Returns:
        int: Current logging level

    Examples:
        >>> getLogLevel()
        20  # logging.INFO
    """
    return LOGGING_LEVEL


# Convenience function for quick logging
def log(level, message, module_name='renderHub'):
    """
    Quick logging function without needing to create a logger instance.

    Args:
        level (str): Log level ('debug', 'info', 'warning', 'error', 'critical')
        message (str): Message to log
        module_name (str): Module name (default: 'renderHub')

    Examples:
        >>> log('info', 'Operation completed')
        >>> log('error', 'Failed to process node')
    """
    logger = getLogger(module_name)
    level_func = getattr(logger, level.lower(), logger.info)
    level_func(message)

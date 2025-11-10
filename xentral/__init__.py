"""
Xentral API integration package for MCP tools.

This package contains individual tool implementations for Xentral ERP API integration.
Each tool is implemented as a separate module inheriting from the base XentralAPIBase class.
"""

from .base import XentralAPIBase

__version__ = "1.0.0"
__author__ = "Xentral MCP Server"

# Export base class for tool implementations
__all__ = ['XentralAPIBase']
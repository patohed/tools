"""
mcp_tools
=========
Librería de herramientas reutilizables para integrarse en MCP Servers.

Uso rápido:
    from mcp_tools.tools.pdf import extract_pdf_content
"""

from importlib.metadata import version, PackageNotFoundError

try:
    __version__: str = version("mcp-tools")
except PackageNotFoundError:
    __version__ = "0.0.0-dev"

__all__ = ["__version__"]

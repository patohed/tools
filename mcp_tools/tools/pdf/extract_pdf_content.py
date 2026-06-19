"""
tools/pdf/extract_pdf_content.py
=================================
Herramienta para extraer texto, tablas y metadatos de archivos PDF
utilizando exclusivamente la librería pdfplumber.

Dependencia requerida:
    pip install pdfplumber
"""

from __future__ import annotations

import os
from typing import Any

import pdfplumber


# ---------------------------------------------------------------------------
# Funciones auxiliares privadas
# ---------------------------------------------------------------------------


def _extract_metadata(pdf: pdfplumber.PDF) -> dict[str, Any]:
    """Extrae y normaliza los metadatos del documento PDF."""
    raw: dict[str, Any] = pdf.metadata or {}
    cleaned: dict[str, Any] = {}
    for key, value in raw.items():
        if isinstance(value, bytes):
            try:
                cleaned[key] = value.decode("utf-8", errors="replace")
            except Exception:
                cleaned[key] = str(value)
        else:
            cleaned[key] = value
    cleaned["total_pages"] = len(pdf.pages)
    return cleaned


def _extract_page_text(page: pdfplumber.page.Page) -> str:
    """Extrae el texto de una página individual."""
    try:
        text: str | None = page.extract_text()
        return text.strip() if text else ""
    except Exception:
        return ""


def _extract_page_tables(page: pdfplumber.page.Page) -> list[list[list[str | None]]]:
    """Extrae todas las tablas de una página individual."""
    try:
        tables: list[list[list[str | None]]] = page.extract_tables()
        return tables if tables else []
    except Exception:
        return []


def _build_page_entry(
    page: pdfplumber.page.Page,
    page_number: int,
    extract_text: bool,
    extract_tables: bool,
) -> dict[str, Any]:
    """Construye el diccionario de datos para una página."""
    return {
        "page_number": page_number,
        "text": _extract_page_text(page) if extract_text else "",
        "tables": _extract_page_tables(page) if extract_tables else [],
    }


# ---------------------------------------------------------------------------
# Función principal pública
# ---------------------------------------------------------------------------


def extract_pdf_content(
    pdf_path: str,
    extract_text: bool = True,
    extract_tables: bool = True,
    extract_metadata: bool = True,
) -> dict[str, Any]:
    """Extrae texto, tablas y metadatos de un archivo PDF.

    Args:
        pdf_path: Ruta absoluta o relativa al archivo PDF.
        extract_text: Si True, extrae el texto de cada página.
        extract_tables: Si True, extrae las tablas de cada página.
        extract_metadata: Si True, extrae los metadatos del documento.

    Returns:
        En caso de éxito::

            {
                "success": True,
                "metadata": {"Title": "...", "total_pages": 10, ...},
                "pages": [
                    {"page_number": 1, "text": "...", "tables": [...]}
                ]
            }

        En caso de error::

            {"success": False, "error": "Descripción del error"}
    """
    if not pdf_path or not isinstance(pdf_path, str):
        return {"success": False, "error": "pdf_path debe ser una cadena no vacía."}

    normalized_path = os.path.normpath(pdf_path)

    if not os.path.exists(normalized_path):
        return {"success": False, "error": f"El archivo no existe: {normalized_path}"}

    if not os.path.isfile(normalized_path):
        return {"success": False, "error": f"La ruta no corresponde a un archivo: {normalized_path}"}

    if not normalized_path.lower().endswith(".pdf"):
        return {"success": False, "error": "El archivo no tiene extensión .pdf."}

    try:
        with pdfplumber.open(normalized_path) as pdf:
            metadata: dict[str, Any] = (
                _extract_metadata(pdf)
                if extract_metadata
                else {"total_pages": len(pdf.pages)}
            )
            pages: list[dict[str, Any]] = [
                _build_page_entry(
                    page=page,
                    page_number=index + 1,
                    extract_text=extract_text,
                    extract_tables=extract_tables,
                )
                for index, page in enumerate(pdf.pages)
            ]

        return {"success": True, "metadata": metadata, "pages": pages}

    except pdfplumber.pdfminer.pdfparser.PDFSyntaxError as exc:
        return {"success": False, "error": f"PDF dañado o formato inválido: {exc}"}
    except PermissionError as exc:
        return {"success": False, "error": f"Sin permisos para leer el archivo: {exc}"}
    except Exception as exc:  # noqa: BLE001
        return {"success": False, "error": f"Error inesperado: {type(exc).__name__}: {exc}"}

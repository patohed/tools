"""
extract_pdf_content.py
======================
Herramienta para extraer texto, tablas y metadatos de archivos PDF
utilizando exclusivamente la librería pdfplumber.

Dependencias:
    pip install pdfplumber

Compatible para integración futura en un MCP Server.
"""

from __future__ import annotations

import os
from typing import Any

import pdfplumber


# ---------------------------------------------------------------------------
# Funciones auxiliares privadas
# ---------------------------------------------------------------------------


def _extract_metadata(pdf: pdfplumber.PDF) -> dict[str, Any]:
    """Extrae los metadatos del documento PDF.

    Args:
        pdf: Instancia abierta de pdfplumber.PDF.

    Returns:
        Diccionario con los metadatos disponibles del documento.
        Puede incluir claves como 'Title', 'Author', 'Creator',
        'Producer', 'CreationDate', 'ModDate', etc.
        Devuelve un diccionario vacío si no hay metadatos.
    """
    raw: dict[str, Any] = pdf.metadata or {}

    # Normalizar: convertir bytes a str cuando sea necesario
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
    """Extrae el texto de una página individual.

    Args:
        page: Instancia de pdfplumber.page.Page.

    Returns:
        Texto extraído como cadena. Devuelve cadena vacía si la página
        no contiene texto o si ocurre un error en la extracción.
    """
    try:
        text: str | None = page.extract_text()
        return text.strip() if text else ""
    except Exception:
        return ""


def _extract_page_tables(page: pdfplumber.page.Page) -> list[list[list[str | None]]]:
    """Extrae todas las tablas de una página individual.

    Cada tabla es una lista de filas; cada fila es una lista de celdas
    (str o None cuando la celda está vacía).

    Args:
        page: Instancia de pdfplumber.page.Page.

    Returns:
        Lista de tablas encontradas en la página.
        Devuelve una lista vacía si no hay tablas o si ocurre un error.
    """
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
    """Construye el diccionario de datos para una página.

    Args:
        page: Instancia de pdfplumber.page.Page.
        page_number: Número de página (base 1).
        extract_text: Si True, extrae el texto de la página.
        extract_tables: Si True, extrae las tablas de la página.

    Returns:
        Diccionario con la estructura::

            {
                "page_number": int,
                "text": str,
                "tables": list
            }
    """
    entry: dict[str, Any] = {"page_number": page_number}

    entry["text"] = _extract_page_text(page) if extract_text else ""
    entry["tables"] = _extract_page_tables(page) if extract_tables else []

    return entry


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

    Utiliza pdfplumber como motor principal de lectura. El resultado
    mantiene la estructura página por página para facilitar el
    procesamiento posterior (p. ej., ingesta en un LLM o MCP Server).

    Args:
        pdf_path: Ruta absoluta o relativa al archivo PDF.
        extract_text: Si True (por defecto), extrae el texto de cada página.
        extract_tables: Si True (por defecto), extrae las tablas de cada página.
        extract_metadata: Si True (por defecto), extrae los metadatos del documento.

    Returns:
        En caso de éxito::

            {
                "success": True,
                "metadata": {
                    "Title": "...",
                    "Author": "...",
                    "total_pages": 10,
                    ...
                },
                "pages": [
                    {
                        "page_number": 1,
                        "text": "Contenido de la página...",
                        "tables": [
                            [["Col A", "Col B"], ["val1", "val2"]],
                            ...
                        ]
                    },
                    ...
                ]
            }

        En caso de error::

            {
                "success": False,
                "error": "Descripción del error"
            }

    Raises:
        No lanza excepciones; todos los errores se capturan y se
        devuelven dentro del campo ``"error"`` del resultado.

    Examples:
        >>> result = extract_pdf_content("informe.pdf")
        >>> if result["success"]:
        ...     for page in result["pages"]:
        ...         print(page["page_number"], page["text"][:80])
    """
    # --- Validaciones previas ------------------------------------------------
    if not pdf_path or not isinstance(pdf_path, str):
        return {"success": False, "error": "pdf_path debe ser una cadena no vacía."}

    normalized_path: str = os.path.normpath(pdf_path)

    if not os.path.exists(normalized_path):
        return {
            "success": False,
            "error": f"El archivo no existe: {normalized_path}",
        }

    if not os.path.isfile(normalized_path):
        return {
            "success": False,
            "error": f"La ruta no corresponde a un archivo: {normalized_path}",
        }

    if not normalized_path.lower().endswith(".pdf"):
        return {
            "success": False,
            "error": "El archivo no tiene extensión .pdf.",
        }

    # --- Extracción ----------------------------------------------------------
    try:
        with pdfplumber.open(normalized_path) as pdf:
            metadata: dict[str, Any] = (
                _extract_metadata(pdf) if extract_metadata else {"total_pages": len(pdf.pages)}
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

        return {
            "success": True,
            "metadata": metadata,
            "pages": pages,
        }

    except pdfplumber.pdfminer.pdfparser.PDFSyntaxError as exc:
        return {"success": False, "error": f"El PDF está dañado o tiene formato inválido: {exc}"}
    except PermissionError as exc:
        return {"success": False, "error": f"Sin permisos para leer el archivo: {exc}"}
    except Exception as exc:  # noqa: BLE001
        return {"success": False, "error": f"Error inesperado: {type(exc).__name__}: {exc}"}


# ---------------------------------------------------------------------------
# Ejemplo de uso ejecutable
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import json
    import sys

    # Permitir pasar la ruta por argumento o usar un valor por defecto
    sample_path: str = sys.argv[1] if len(sys.argv) > 1 else "sample.pdf"

    print(f"Procesando: {sample_path}\n{'=' * 50}")

    result: dict[str, Any] = extract_pdf_content(
        pdf_path=sample_path,
        extract_text=True,
        extract_tables=True,
        extract_metadata=True,
    )

    if not result["success"]:
        print(f"[ERROR] {result['error']}")
        sys.exit(1)

    # Metadatos
    print("[METADATOS]")
    for key, value in result["metadata"].items():
        print(f"  {key}: {value}")

    print(f"\n[PÁGINAS TOTALES] {result['metadata'].get('total_pages', '?')}\n")

    # Contenido por página (primeras 3 páginas como muestra)
    for page in result["pages"][:3]:
        print(f"--- Página {page['page_number']} ---")
        text_preview: str = page["text"][:200].replace("\n", " ")
        print(f"  Texto: {text_preview!r}{'...' if len(page['text']) > 200 else ''}")
        print(f"  Tablas encontradas: {len(page['tables'])}")
        for t_idx, table in enumerate(page["tables"], start=1):
            print(f"    Tabla {t_idx}: {len(table)} fila(s), {len(table[0]) if table else 0} col(s)")

    # Volcado completo opcional
    print("\n[JSON COMPLETO] (primeras 2 páginas)")
    preview: dict[str, Any] = {
        "success": result["success"],
        "metadata": result["metadata"],
        "pages": result["pages"][:2],
    }
    print(json.dumps(preview, ensure_ascii=False, indent=2, default=str))

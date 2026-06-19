# extract_pdf_content

Extrae **texto**, **tablas** y **metadatos** de archivos PDF usando `pdfplumber`.

---

## Instalación

```bash
pip install "mcp-tools[pdf] @ git+https://github.com/patohed/tools"
```

Para fijar versión en el `pyproject.toml` del MCP:

```toml
dependencies = [
    'mcp-tools[pdf] @ git+https://github.com/patohed/tools@v0.1.0',
]
```

---

## Firma

```python
def extract_pdf_content(
    pdf_path: str,
    extract_text: bool = True,
    extract_tables: bool = True,
    extract_metadata: bool = True,
) -> dict:
```

### Parámetros

| Parámetro | Tipo | Default | Descripción |
|---|---|---|---|
| `pdf_path` | `str` | — | Ruta al archivo PDF |
| `extract_text` | `bool` | `True` | Extraer texto por página |
| `extract_tables` | `bool` | `True` | Extraer tablas por página |
| `extract_metadata` | `bool` | `True` | Extraer metadatos del documento |

### Respuesta exitosa

```json
{
  "success": true,
  "metadata": {
    "Title": "Informe Q1",
    "Author": "Empresa SA",
    "total_pages": 5
  },
  "pages": [
    {
      "page_number": 1,
      "text": "Contenido de la página...",
      "tables": [
        [["Col A", "Col B"], ["val1", "val2"]]
      ]
    }
  ]
}
```

### Respuesta en error

```json
{
  "success": false,
  "error": "El archivo no existe: /ruta/al/archivo.pdf"
}
```

---

## Integración en un MCP existente

### Con `mcp` (SDK oficial)

En el archivo donde registrás tus tools (p. ej. `server.py`):

```python
import json
from mcp_tools.tools.pdf import extract_pdf_content

# 1. Declarar la tool en list_tools()
Tool(
    name="extract_pdf_content",
    description="Extrae texto, tablas y metadatos de un archivo PDF.",
    inputSchema={
        "type": "object",
        "properties": {
            "pdf_path":         {"type": "string",  "description": "Ruta al PDF"},
            "extract_text":     {"type": "boolean", "default": True},
            "extract_tables":   {"type": "boolean", "default": True},
            "extract_metadata": {"type": "boolean", "default": True},
        },
        "required": ["pdf_path"],
    },
)

# 2. Ejecutar en call_tool()
if name == "extract_pdf_content":
    result = extract_pdf_content(**arguments)
    return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, default=str))]
```

### Con `fastmcp`

```python
from fastmcp import FastMCP
from mcp_tools.tools.pdf import extract_pdf_content

mcp = FastMCP("mi-servidor")

@mcp.tool()
def extract_pdf_content_tool(
    pdf_path: str,
    extract_text: bool = True,
    extract_tables: bool = True,
    extract_metadata: bool = True,
) -> dict:
    """Extrae texto, tablas y metadatos de un archivo PDF."""
    return extract_pdf_content(pdf_path, extract_text, extract_tables, extract_metadata)
```

---

## Uso directo (sin MCP)

```python
from mcp_tools.tools.pdf import extract_pdf_content

result = extract_pdf_content("informe.pdf")

if result["success"]:
    print(f"Páginas: {result['metadata']['total_pages']}")
    for page in result["pages"]:
        print(f"Página {page['page_number']}: {page['text'][:100]}")
else:
    print(f"Error: {result['error']}")
```

---

## Dependencia directa

```
pdfplumber>=0.11
```

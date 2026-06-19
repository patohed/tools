# tools — Librería de herramientas para MCP Servers

Repositorio centralizado de herramientas reutilizables para los MCP Servers de la empresa.

Cada tool es **autocontenida**, está **tipada**, maneja errores de forma robusta y viene con su propio README de integración.

---

## Instalación desde cualquier MCP

```bash
# Solo la categoría que necesitás
pip install "mcp-tools[pdf] @ git+https://github.com/patohed/tools"

# Todas las categorías
pip install "mcp-tools[all] @ git+https://github.com/patohed/tools"

# Versión fija (recomendado en producción)
pip install "mcp-tools[pdf] @ git+https://github.com/patohed/tools@v0.1.0"
```

---

## Herramientas disponibles

### PDF
| Tool | Descripción | Dependencia |
|---|---|---|
| [`extract_pdf_content`](mcp_tools/tools/pdf/README.md) | Extrae texto, tablas y metadatos de PDFs | `pdfplumber` |

### Web
| Tool | Descripción | Dependencia |
|---|---|---|
| *(próximamente)* | — | — |

---

## Estructura del repo

```
tools/
├── pyproject.toml                   ← paquete instalable pip
└── mcp_tools/
    └── tools/
        ├── pdf/
        │   ├── extract_pdf_content.py
        │   └── README.md            ← guía de integración al MCP
        └── web/
            └── README.md
```

---

## Cómo agregar una nueva tool

1. Crear carpeta: `mcp_tools/tools/<categoria>/`
2. Agregar la función principal en `<nombre_tool>.py`
3. Exportar en `__init__.py` de la categoría
4. Agregar dependencia en `pyproject.toml` bajo `[project.optional-dependencies]`
5. Crear `README.md` con la guía de integración
6. Bump de versión en `pyproject.toml` y `git tag vX.Y.Z`

---

## Convenciones

- Python 3.11+
- Type hints completos
- Funciones públicas devuelven `dict` con `"success": bool`
- Funciones auxiliares privadas con prefijo `_`
- Sin side-effects externos (sin logging global, sin sys.exit)
- Compatible con integración directa en `@app.call_tool()` o `@mcp.tool()`

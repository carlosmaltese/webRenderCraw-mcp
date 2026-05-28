# Configurar webRenderCraw MCP en un Proyecto Nuevo

**Fecha:** 2026-05-05  
**Versión MCP:** 1.1

## 🎯 Opciones de Configuración

Tienes 3 formas de usar el MCP en un proyecto nuevo:

---

## Opción 1: Usar el MCP Instalado Globalmente (MÁS SIMPLE)

Si ya lo instalaste en tu sistema, simplemente está disponible en Cursor sin hacer nada más.

### ✅ Ya está listo si:
- Ejecutaste `pip install -e /Users/cmaltese/claude/webRenderCraw-mcp`
- Instalaste a través de `./install.sh`
- El comando `webRenderCraw-mcp` está en tu PATH

### ✓ No necesitas hacer nada adicional

Las herramientas aparecerán automáticamente en cualquier proyecto nuevo en Cursor.

---

## Opción 2: Usar en un Proyecto Local (RECOMENDADO PARA DESARROLLO)

Si quieres usar el MCP en un proyecto específico:

### Paso 1: Copia el MCP a tu proyecto

```bash
# En tu nuevo proyecto
cp -r /Users/cmaltese/claude/webRenderCraw-mcp ./webRenderCraw-mcp
```

### Paso 2: Instala localmente

```bash
cd webRenderCraw-mcp
pip install -e .
```

### Paso 3: Configura Cursor (si es necesario)

Crea `.cursor/mcp-config.json` en tu proyecto:

```json
{
  "mcpServers": {
    "webRenderCraw-mcp": {
      "command": "webRenderCraw-mcp",
      "type": "stdio"
    }
  }
}
```

---

## Opción 3: Como Dependencia en pyproject.toml

Si tu proyecto usa Python y tiene `pyproject.toml`:

### Paso 1: Agrega a `pyproject.toml`

```toml
[project]
dependencies = [
    "webRenderCraw-mcp @ file:///path/to/webRenderCraw-mcp",
    # ... otras dependencias
]
```

O desde PyPI (si lo publicas):

```toml
[project]
dependencies = [
    "webRenderCraw-mcp>=1.1.0",
]
```

### Paso 2: Instala

```bash
pip install -e .
```

---

## Opción 4: Usar el Agente Salesforce (PARA SCRAPING ESPECÍFICO)

Si solo quieres descargar documentación de Salesforce:

### Paso 1: Copia el script del agente

```bash
cp /Users/cmaltese/claude/webRenderCraw-mcp/salesforce-scraper-agent.py ./
```

### Paso 2: Ejecuta directamente

```bash
python3 salesforce-scraper-agent.py
```

O modifica para tu caso de uso específico.

---

## 🎓 Ejemplos por Tipo de Proyecto

### Para un Proyecto Python

```
my-project/
├── pyproject.toml
├── requirements.txt
├── src/
│   └── my_app/
│       └── main.py
├── .cursor/
│   └── mcp-config.json      ← Configuración Cursor
└── .gitignore
```

**pyproject.toml:**
```toml
[project]
name = "my-project"
version = "0.1.0"
dependencies = [
    "webRenderCraw-mcp @ file:///Users/cmaltese/claude/webRenderCraw-mcp"
]
```

**Ejecutar:**
```bash
pip install -e .
# Cursor detecta automáticamente el MCP
```

---

### Para un Proyecto Web (Node.js/React)

```
my-web-app/
├── package.json
├── src/
├── .cursor/
│   └── mcp-config.json      ← Configuración Cursor
└── .gitignore
```

**.cursor/mcp-config.json:**
```json
{
  "mcpServers": {
    "webRenderCraw-mcp": {
      "command": "webRenderCraw-mcp",
      "type": "stdio"
    }
  }
}
```

**Instalación previa requerida:**
```bash
# Una vez en tu sistema
pip install /Users/cmaltese/claude/webRenderCraw-mcp
```

---

### Para un Proyecto de Documentación

```
my-docs/
├── docs/
├── scripts/
│   └── download-docs.py     ← Script personalizado
├── .cursor/
│   └── mcp-config.json
└── .gitignore
```

**scripts/download-docs.py:**
```python
#!/usr/bin/env python3
"""Descarga documentación con MCP."""

import asyncio
from pathlib import Path
from webrendercraw_mcp.image_handler import process_markdown_images

async def download_docs():
    """Descarga documentación de tu API."""
    # Usar el MCP para descargar
    pass

if __name__ == "__main__":
    asyncio.run(download_docs())
```

---

## 🔧 Configuración de Cursor por Proyecto

### Para UN proyecto específico:

Crea `.cursor/mcp-config.json`:

```json
{
  "mcpServers": {
    "webRenderCraw-mcp": {
      "command": "webRenderCraw-mcp",
      "type": "stdio"
    }
  }
}
```

### Para TODOS tus proyectos:

Edita `~/.cursor/mcp-config.json`:

```json
{
  "mcpServers": {
    "webRenderCraw-mcp": {
      "command": "webRenderCraw-mcp",
      "type": "stdio"
    }
  }
}
```

---

## 💡 Casos de Uso Específicos

### Caso 1: Descargar Documentación de API

```python
# En tu proyecto
from webrendercraw_mcp.crawler import crawl_docs
import asyncio

async def setup_docs():
    """Descarga la documentación de tu API."""
    docs = await crawl_docs(
        "https://api.example.com/docs",
        max_pages=100
    )
    # Procesar docs...

asyncio.run(setup_docs())
```

### Caso 2: Crear Base de Conocimiento

```python
from pathlib import Path
from webrendercraw_mcp.image_handler import process_markdown_images

output_dir = Path("./knowledge-base")
markdown, images = await process_markdown_images(
    markdown_content,
    base_url,
    output_dir
)
```

### Caso 3: Usar en Tests

```python
import pytest
from webrendercraw_mcp.crawler import fetch_page

@pytest.mark.asyncio
async def test_fetch_documentation():
    """Verifica que podemos obtener documentación."""
    result = await fetch_page("https://docs.example.com")
    assert result["title"]
    assert result["markdown"]
```

---

## 📦 Distribución de Proyecto

Si quieres compartir tu proyecto con el MCP incluido:

### Opción A: Incluir referencia

```bash
# En tu repo
git submodule add https://github.com/tu-repo/webRenderCraw-mcp ./vendor/webRenderCraw-mcp

# En pyproject.toml
dependencies = [
    "webRenderCraw-mcp @ file:///./vendor/webRenderCraw-mcp"
]
```

### Opción B: Copiar en el proyecto

```bash
# Copiar todo el MCP a tu proyecto
cp -r /Users/cmaltese/claude/webRenderCraw-mcp ./libs/webRenderCraw-mcp

# Actualizar referencias
```

### Opción C: Publicar en PyPI

```bash
# Desde el directorio del MCP
python -m build
twine upload dist/*
```

Luego en tu proyecto:
```toml
dependencies = ["webRenderCraw-mcp>=1.1.0"]
```

---

## 🚀 Verificación Rápida

Para verificar que el MCP está listo en tu proyecto:

```bash
# Test 1: ¿Está en PATH?
which webRenderCraw-mcp

# Test 2: ¿Se puede importar?
python3 -c "from webrendercraw_mcp.crawler import fetch_page; print('✓ OK')"

# Test 3: ¿Detecta Cursor?
ls -la .cursor/mcp-config.json

# Test 4: ¿Está configurado?
cat .cursor/mcp-config.json | grep webRenderCraw-mcp
```

Si todos dan ✓, está listo.

---

## 🎯 Recomendación por Escenario

| Escenario | Opción | Motivo |
|-----------|--------|--------|
| Proyecto Python nuevo | Opción 2 | Control total, aislado |
| Proyecto Web nuevo | Opción 1 | Global, sin necesidad de configurar |
| Desarrollo del MCP | Opción 2 | Cambios se reflejan automáticamente |
| Documentación del proyecto | Opción 4 | Script dedicado para eso |
| Compartir con equipo | Opción B | Incluido en el repo |
| Producción | PyPI | Versionado y controlado |

---

## ❓ Preguntas Frecuentes

### P: ¿Debo instalar para cada proyecto?
**R:** No. Si instalaste globalmente (`pip install -e /path`), aparece en todos.

### P: ¿Puedo usar versiones diferentes?
**R:** Sí, si usas venv por proyecto:
```bash
python -m venv venv
source venv/bin/activate
pip install /Users/cmaltese/claude/webRenderCraw-mcp
```

### P: ¿Cómo actualizo a una versión nueva?
**R:** Si es global:
```bash
cd /Users/cmaltese/claude/webRenderCraw-mcp
git pull
pip install -e . --upgrade
```

### P: ¿Funciona sin internet?
**R:** Sí, después de descargar la documentación.

### P: ¿Puedo desactivar el MCP?
**R:** Comenta en `.cursor/mcp-config.json` o elimina la entrada.

---

## 📚 Más Recursos

- `README.md` - Documentación general
- `IMPROVEMENTS_v1.1.md` - Nuevas características
- `SALESFORCE-SCRAPER.md` - Agente específico para Salesforce
- `INSTALLATION_COMPLETE.md` - Guía de instalación

---

**¡Listo para usar en tu proyecto!** 🚀

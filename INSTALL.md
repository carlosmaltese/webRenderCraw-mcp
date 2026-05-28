# webRenderCraw MCP - Installation Guide

**webRenderCraw MCP** es un Model Context Protocol (MCP) para Cursor IDE que proporciona herramientas avanzadas de web scraping usando Playwright y BeautifulSoup4.

## Características

- ✅ **fetch_page** - Obtén el contenido de una página web como Markdown
- ✅ **crawl_docs** - Explora sitios de documentación usando navegación lateral
- ✅ **crawl_site** - Rastrea recursivamente sitios web completos
- ✅ Renderizado JavaScript (Playwright con Chromium headless)
- ✅ Conversión automática HTML → Markdown
- ✅ Limpieza de elementos de navegación (headers, footers, sidebars)

## Requisitos Previos

- **Python 3.11+**
- **pip** (gestor de paquetes de Python)
- **Cursor IDE** (v0.40+)
- **Sistema operativo**: macOS, Linux o Windows

## Métodos de Instalación

### Opción 1: Script Bash (macOS/Linux)

El más rápido y recomendado:

```bash
cd /path/to/webRenderCraw-mcp
chmod +x install.sh
./install.sh
```

### Opción 2: Script Python (Multiplataforma)

Compatible con macOS, Linux y Windows:

```bash
cd /path/to/webRenderCraw-mcp
python3 install.py
```

O desde cualquier directorio:

```bash
python3 /ruta/al/webRenderCraw-mcp/install.py
```

### Opción 3: Instalación Manual

Si prefieres hacerlo paso a paso:

#### Paso 1: Instalar el paquete

```bash
cd /path/to/webRenderCraw-mcp
pip install -e .
```

#### Paso 2: Instalar navegadores Playwright

```bash
python3 -m playwright install chromium
```

#### Paso 3: Configurar Cursor

Edita o crea `~/.cursor/mcp-config.json`:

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

#### Paso 4: Reiniciar Cursor

Cierra completamente Cursor y reabre.

## Verificación de la Instalación

Después de instalar, verifica que todo funciona:

```bash
# Verifica que el comando está disponible
webRenderCraw-mcp --help

# Verifica la configuración de Cursor
cat ~/.cursor/mcp-config.json
```

## Ubicaciones de Configuración

### macOS
```
~/.cursor/mcp-config.json
```

### Linux (XDG)
```
~/.config/Cursor/mcp-config.json
o
$XDG_CONFIG_HOME/Cursor/mcp-config.json
```

### Windows
```
%APPDATA%\Cursor\mcp-config.json
```

## Solución de Problemas

### ❌ "webRenderCraw-mcp: command not found"

**Solución**: Asegúrate de que el PATH está actualizado después de instalar:

```bash
# Actualiza el PATH
export PATH="$HOME/.local/bin:$PATH"

# O reinstala en modo editable
pip install -e /path/to/webRenderCraw-mcp
```

### ❌ "ModuleNotFoundError: No module named 'mcp'"

**Solución**: Reinstala las dependencias:

```bash
cd /path/to/webRenderCraw-mcp
pip install -e .
```

### ❌ "Playwright browsers not found"

**Solución**: Instala los navegadores de Playwright:

```bash
python3 -m playwright install chromium
```

### ❌ Las herramientas no aparecen en Cursor

**Solución**:
1. Verifica que `mcp-config.json` existe y está bien formado
2. Reinicia Cursor completamente (File → Exit / ⌘Q)
3. Comprueba los logs: View → Output → Cursor Agent

## Uso en Cursor

Una vez instalado, las herramientas estarán disponibles cuando uses Cursor como agente:

### fetch_page
```python
# Obtén el contenido de una página
resultado = await fetch_page("https://example.com")
# Devuelve: {"url", "title", "markdown"}
```

### crawl_docs
```python
# Rastrea un sitio de documentación
resultados = await crawl_docs(
    "https://docs.example.com",
    max_pages=50
)
# Devuelve: Lista de {"url", "title", "markdown"}
```

### crawl_site
```python
# Rastrea recursivamente un sitio
resultados = await crawl_site(
    "https://example.com",
    max_pages=100
)
# Devuelve: Lista de {"url", "title", "markdown"}
```

## Actualización

Para actualizar el MCP a la última versión:

```bash
cd /path/to/webRenderCraw-mcp
git pull origin main
pip install -e . --upgrade
```

## Desinstalación

Para remover completamente el MCP:

```bash
# Desinstala el paquete
pip uninstall webRenderCraw-mcp

# Opcionalmente, elimina la configuración de Cursor
rm ~/.cursor/mcp-config.json

# O solo elimina la entrada del MCP del JSON
```

## Soporte y Problemas

Si encuentras problemas:

1. **Revisa los logs de Cursor**: View → Output → Cursor Agent
2. **Verifica la configuración**: `cat ~/.cursor/mcp-config.json`
3. **Prueba el MCP directamente**: `webRenderCraw-mcp`
4. **Limpia el cache de pip**: `pip cache purge && pip install -e .`

## Desarrollo y Contribuciones

Para modificar el código:

```bash
cd /path/to/webRenderCraw-mcp

# Instala en modo editable
pip install -e .

# Realiza cambios en src/webrendercraw_mcp/

# Los cambios se reflejan automáticamente
```

## Licencia

MIT - Ver LICENSE para detalles

---

**¿Necesitas ayuda?** Consulta la documentación de MCP:
- https://modelcontextprotocol.io/
- https://docs.cursor.sh/

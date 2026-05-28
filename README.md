# webRenderCraw MCP

> **Model Context Protocol (MCP) para Cursor IDE** - Herramientas avanzadas de web scraping con Playwright y conversión a Markdown

![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green)
![MCP Protocol](https://img.shields.io/badge/Protocol-MCP%201.0-purple)

## 🎯 Características

- **fetch_page** - Obtén el contenido limpio de cualquier página web en Markdown
- **crawl_docs** - Rastrea automáticamente sitios de documentación mediante menús laterales
- **crawl_site** - Explora recursivamente sitios web completos manteniendo el mismo dominio
- 🚀 **Renderizado JavaScript** - Soporta SPA, React, Angular, LWC con Playwright
- 🧹 **Limpieza automática** - Elimina headers, footers, sidebars y banners
- 📄 **Conversión Markdown** - HTML → Markdown preservando estructura y formato
- ⚡ **Operaciones asincrónicas** - Rendimiento optimizado con batches concurrentes

## 📋 Requisitos

- **Python 3.11+**
- **pip** (gestor de paquetes Python)
- **Cursor IDE** v0.40+
- Sistema operativo: macOS, Linux o Windows

## 🚀 Instalación Rápida

### Método 1: Script Bash (Recomendado)

```bash
cd /path/to/webRenderCraw-mcp
chmod +x install.sh
./install.sh
```

### Método 2: Script Python (Multiplataforma)

```bash
python3 /path/to/webRenderCraw-mcp/install.py
```

### Método 3: Manual

```bash
cd /path/to/webRenderCraw-mcp
pip install -e .
python3 -m playwright install chromium
```

Luego configura `~/.cursor/mcp-config.json`:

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

**Finalmente, reinicia Cursor IDE.**

## 📖 Uso

Las herramientas están disponibles cuando usas Cursor como agente:

### fetch_page
```python
resultado = await fetch_page("https://example.com/docs")
# Retorna: {"url": str, "title": str, "markdown": str}
```

**Parámetros:**
- `url` (str): URL completa a obtener (http:// o https://)

**Retorna:**
- `url`: URL canónica de la página
- `title`: Título extraído del <title> o <h1>
- `markdown`: Contenido limpio en Markdown

---

### crawl_docs
```python
resultados = await crawl_docs(
    "https://docs.example.com",
    max_pages=50
)
# Retorna: List[{"url": str, "title": str, "markdown": str}]
```

**Parámetros:**
- `url` (str): URL inicial del sitio de documentación
- `max_pages` (int): Máximo de páginas a crawlear (default: 50)

**Optimizado para:**
- Sitios de documentación
- Navegación mediante sidebar
- Menús y tablas de contenido

---

### crawl_site
```python
resultados = await crawl_site(
    "https://example.com",
    max_pages=100
)
# Retorna: List[{"url": str, "title": str, "markdown": str}]
```

**Parámetros:**
- `url` (str): URL inicial (semilla del crawl)
- `max_pages` (int): Máximo de páginas a crawlear (default: 50)

**Características:**
- Rastrea recursivamente (BFS - breadth-first search)
- Mantiene el mismo origen (esquema + host)
- Salta automáticamente archivos binarios (.pdf, .jpg, etc.)
- Limpia URLs de búsqueda y login

## 🛠️ Comandos Útiles

### Verificar instalación
```bash
./verify.sh
```

Verifica que todo está correctamente instalado y configurado.

### Ejecutar en desarrollo
```bash
./run-dev.py
```

Ejecuta el servidor MCP localmente para pruebas.

### Desinstalar
```bash
./uninstall.sh
```

Elimina el MCP de tu sistema.

## 🔧 Configuración Avanzada

### Aumentar el límite de páginas

Por defecto, `crawl_docs` y `crawl_site` tienen un máximo de 50 páginas. Puedes aumentarlo:

```python
# Rastrea hasta 200 páginas
resultados = await crawl_docs(
    "https://docs.example.com",
    max_pages=200
)
```

⚠️ **Nota**: Tiempos más largos con más páginas.

### Configuración de Playwright

Edita `src/webrendercraw_mcp/crawler.py` para cambiar:

```python
# Timeout de carga (ms)
await page.goto(url, wait_until="networkidle", timeout=60_000)

# Tamaño de ventana
"viewport": {"width": 1280, "height": 900}

# Argumentos del navegador
args=[
    "--no-sandbox",
    "--disable-gpu",
    "--disable-dev-shm-usage",
]
```

## 📊 Estructura del Proyecto

```
webRenderCraw-mcp/
├── src/webrendercraw_mcp/
│   ├── __init__.py
│   ├── server.py          # Servidor MCP FastMCP
│   ├── crawler.py         # Lógica de scraping
│   └── converter.py       # Conversión HTML → Markdown
├── install.sh             # Instalador bash
├── install.py             # Instalador Python
├── uninstall.sh           # Desinstalador
├── verify.sh              # Script de verificación
├── run-dev.py             # Ejecución local
├── pyproject.toml         # Configuración de proyecto
├── INSTALL.md             # Guía de instalación
└── README.md              # Este archivo
```

## 🐛 Solución de Problemas

### "webRenderCraw-mcp: command not found"

```bash
# Reinstala el paquete
pip install -e /path/to/webRenderCraw-mcp

# O agrega a tu PATH
export PATH="$HOME/.local/bin:$PATH"
```

### Las herramientas no aparecen en Cursor

1. Verifica `~/.cursor/mcp-config.json` existe y es válido
2. Reinicia Cursor completamente (⌘Q en macOS)
3. Revisa logs: View → Output → Cursor Agent

### Error "No module named 'mcp'"

```bash
pip install -e /path/to/webRenderCraw-mcp
```

### Playwright browsers not found

```bash
python3 -m playwright install chromium
```

### Timeout en páginas lentas

Aumenta el timeout en `crawler.py`:

```python
await page.goto(url, wait_until="networkidle", timeout=120_000)  # 120 segundos
```

## 🚦 Status

- ✅ Fetch de páginas
- ✅ Conversión HTML → Markdown
- ✅ Crawl de documentación
- ✅ Crawl de sitios completos
- ✅ Limpieza de navegación
- ✅ Soporte JavaScript/SPA
- 🔄 Caché de páginas (próximamente)
- 🔄 Soporte de autenticación (próximamente)

## 📝 Licencia

MIT - Ver LICENSE para detalles

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📚 Referencias

- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Cursor IDE Docs](https://docs.cursor.sh/)
- [Playwright Documentation](https://playwright.dev/python/)
- [FastMCP](https://github.com/jlowin/fastmcp)

---

**¿Preguntas?** Consulta INSTALL.md para detalles específicos de instalación.

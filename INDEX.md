# webRenderCraw MCP - Índice de Archivos

Bienvenido al paquete de instalación completo de **webRenderCraw MCP** para Cursor IDE.

## 📍 Localización

Todos los archivos están en: `/Users/cmaltese/claude/webRenderCraw-mcp/`

## 🎯 Por Dónde Empezar

**→ Si acabas de descargar esto, lee primero: [QUICKSTART.md](QUICKSTART.md)**

## 📚 Estructura de Archivos

### 🚀 Instaladores (elige uno)

| Archivo | Descripción | Plataformas |
|---------|-------------|------------|
| **install.sh** | Script Bash automático (RECOMENDADO) | macOS, Linux |
| **install.py** | Script Python automático | macOS, Linux, Windows |

**Cómo usar:**
```bash
cd /Users/cmaltese/claude/webRenderCraw-mcp
./install.sh  # O: python3 install.py
```

### 🔧 Herramientas de Gestión

| Archivo | Descripción |
|---------|-------------|
| **uninstall.sh** | Desinstala completamente el MCP |
| **verify.sh** | Verifica la instalación y genera diagnóstico |
| **run-dev.py** | Ejecuta el MCP localmente en modo desarrollo |

### 📖 Documentación

| Archivo | Propósito | Lee si... |
|---------|----------|----------|
| **QUICKSTART.md** | Guía rápida de instalación y uso | Acabas de instalar o tienes dudas |
| **README.md** | Documentación completa con características | Quieres saber qué es y qué hace |
| **INSTALL.md** | Guía detallada + solución de problemas | Tienes problemas de instalación |
| **MCP_CONFIG_GUIDE.md** | Configuración avanzada de Cursor | Quieres opciones avanzadas |
| **INSTALLATION_SUMMARY.txt** | Resumen visual de archivos | Quieres una vista rápida |
| **INDEX.md** | Este archivo | Necesitas orientarte |

### ⚙️ Configuración

| Archivo | Descripción |
|---------|-------------|
| **webRenderCraw-mcp.conf** | Opciones de configuración del MCP |

## 🎯 Flujo de Instalación Recomendado

```
1. Leo QUICKSTART.md (2 min)
   ↓
2. Ejecuto ./install.sh (5 min)
   ↓
3. Reinicio Cursor IDE
   ↓
4. ¡Herramientas disponibles automáticamente!
```

## 🛠️ Comandos Principales

### Instalar
```bash
cd /Users/cmaltese/claude/webRenderCraw-mcp
./install.sh
```

### Verificar
```bash
./verify.sh
```

### Desinstalar
```bash
./uninstall.sh
```

### Ejecutar localmente
```bash
./run-dev.py
```

## 📊 Lo Que Obtienes

### 3 Herramientas Principales

1. **fetch_page(url)** - Obtén cualquier página como Markdown
2. **crawl_docs(url, max_pages=50)** - Rastrea documentación
3. **crawl_site(url, max_pages=50)** - Explora sitios web

### Características

- ✅ Renderizado JavaScript completo (Playwright + Chromium)
- ✅ Limpieza automática de navegación y elementos innecesarios
- ✅ Conversión HTML → Markdown de calidad
- ✅ Soporte para SPA/React/Angular/LWC
- ✅ Operaciones asincrónicas optimizadas

## ❓ Solución Rápida de Problemas

| Problema | Solución |
|----------|----------|
| Las herramientas no aparecen | Reinicia Cursor completamente (⌘Q) |
| "command not found" | Ejecuta `verify.sh` para diagnóstico |
| Módulos no encontrados | Ejecuta `pip install -e .` |
| Errores de Playwright | Ejecuta `python3 -m playwright install chromium` |

**Para más: lee [INSTALL.md](INSTALL.md)**

## 📖 Documentación Detallada

### Para Instalar
→ [INSTALL.md](INSTALL.md)

### Para Usar
→ [QUICKSTART.md](QUICKSTART.md) o [README.md](README.md)

### Para Configurar
→ [MCP_CONFIG_GUIDE.md](MCP_CONFIG_GUIDE.md)

### Para Resolver Problemas
→ [INSTALL.md - Troubleshooting](INSTALL.md#solución-de-problemas)

## 🎁 Extra

- Script de verificación completo: `./verify.sh`
- Desinstalador limpio: `./uninstall.sh`
- Desarrollo local: `./run-dev.py`
- Configuración personalizable: `webRenderCraw-mcp.conf`

## 🚀 Próximos Pasos

1. **Lee**: [QUICKSTART.md](QUICKSTART.md)
2. **Instala**: `./install.sh`
3. **Reinicia**: Cursor IDE
4. **Usa**: Las herramientas en Cursor Agent

## 📞 Soporte

Si tienes problemas:

1. Ejecuta `./verify.sh` para diagnóstico automático
2. Lee [INSTALL.md](INSTALL.md) - Sección de Troubleshooting
3. Consulta los logs de Cursor: View → Output → Cursor Agent

---

**¡Listo para instalar!** 🚀

Ejecuta: `cd /Users/cmaltese/claude/webRenderCraw-mcp && ./install.sh`

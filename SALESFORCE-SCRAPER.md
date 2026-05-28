# Salesforce Documentation Scraper Agent

**Agente inteligente que rastrea y descarga automáticamente toda la documentación oficial de Salesforce** usando el MCP `webRenderCraw-mcp`.

## 🎯 Características

- ✅ Rascrrea múltiples secciones de documentación
- ✅ Conversión automática a Markdown y JSON
- ✅ Almacenamiento estructurado por categorías
- ✅ Deduplicación inteligente de URLs
- ✅ Reintentos automáticos ante fallos
- ✅ Logging detallado de progreso
- ✅ Estadísticas finales y resumen

## 📚 Secciones que Descarga

El agente rastrea automáticamente:

1. **Developer Documentation** - Guía completa de desarrollo
2. **Admin Guide** - Administración de Salesforce
3. **API References** - Documentación de APIs
4. **Lightning Web Components (LWC)** - Componentes web
5. **Apex Development** - Programación Apex

## 🚀 Cómo Usar

### Requisito Previo

Primero asegúrate de haber instalado el MCP:

```bash
cd /Users/cmaltese/claude/webRenderCraw-mcp
./install.sh
```

### Ejecución Rápida

Ejecuta el script Bash:

```bash
cd /Users/cmaltese/claude/webRenderCraw-mcp
chmod +x run-salesforce-scraper.sh
./run-salesforce-scraper.sh
```

O ejecuta directamente con Python:

```bash
python3 /Users/cmaltese/claude/webRenderCraw-mcp/salesforce-scraper-agent.py
```

### Ejecución Personalizada

Puedes modificar el script Python para rascrear solo secciones específicas:

```python
from salesforce_scraper_agent import SalesforceScraperAgent
import asyncio

async def main():
    agent = SalesforceScraperAgent()
    
    # Solo descargar Apex y LWC
    await agent.run(sections=["apex", "lwc"])

asyncio.run(main())
```

## 📁 Estructura de Salida

Los documentos se guardan en `~/.cache/salesforce-docs/`:

```
~/.cache/salesforce-docs/
├── developer/
│   ├── Getting-Started.md
│   ├── Development-Guide.md
│   └── json/
│       ├── Getting-Started.json
│       └── Development-Guide.json
├── admin/
│   ├── Admin-Basics.md
│   └── json/
│       └── Admin-Basics.json
├── api/
│   ├── REST-API.md
│   ├── SOAP-API.md
│   └── json/
│       ├── REST-API.json
│       └── SOAP-API.json
├── lwc/
│   ├── LWC-Guide.md
│   └── json/
│       └── LWC-Guide.json
├── apex/
│   ├── Apex-Basics.md
│   └── json/
│       └── Apex-Basics.json
├── index.json          # Índice de todas las páginas
└── scraper.log        # Log de ejecución
```

## 📊 Archivos Generados

### Markdown (.md)

Cada página se guarda como Markdown limpio con:

```markdown
# Título de la Página

**URL:** [enlace](url)  
**Descargado:** 2026-05-05T10:37:00  
**Categoría:** developer

---

[Contenido HTML convertido a Markdown]
```

### JSON (.json)

Archivo JSON con metadatos completos:

```json
{
  "url": "https://developer.salesforce.com/docs/...",
  "title": "Getting Started",
  "content": "...",
  "category": "developer",
  "downloaded_at": "2026-05-05T10:37:00",
  "source": "salesforce_docs"
}
```

### Índice (index.json)

Índice maestro con todas las páginas descargadas y estadísticas.

## 📈 Estadísticas

El agente genera un resumen al finalizar:

```
Estadísticas de Scraping:
├─ Páginas descargadas: 342
├─ Páginas fallidas: 5
├─ Tasa de éxito: 98.6%
├─ Bytes descargados: 45,234,567
├─ Duración: 523.4s
└─ Categorías: developer=82, admin=56, api=124, lwc=45, apex=35
```

## 🔧 Configuración Avanzada

### Cambiar Directorio de Salida

```python
agent = SalesforceScraperAgent(
    output_dir=Path("/ruta/personalizada")
)
```

### Ajustar Máximo de Páginas por Sección

En `salesforce-scraper-agent.py`, línea ~328:

```python
pages = await self.scrape_documentation_section(
    base_url,
    category=section,
    max_pages=200,  # Aumentar aquí
)
```

### Agregar Nuevas Secciones

Edita `SALESFORCE_DOC_URLS` en el script:

```python
SALESFORCE_DOC_URLS = {
    "developer": "https://developer.salesforce.com/docs",
    "admin": "https://help.salesforce.com/s/articleView?id=sf.admin_guide.htm",
    # Agregar nueva sección
    "lightning": "https://developer.salesforce.com/docs/atlas.en-us.lightning.meta/lightning/",
}
```

## 🐛 Solución de Problemas

### Error: "webRenderCraw-mcp not found"

```bash
# Instala primero el MCP
./install.sh
```

### Timeout en descarga

Los reintentos automáticos manejan fallos:
- Intento 1: Inmediato
- Intento 2: Espera 1 segundo
- Intento 3: Espera 2 segundos

### Memoria insuficiente

Si descargas demasiadas páginas:

1. Reduce `max_pages` en el script
2. Ejecuta secciones por separado
3. Limpia caché: `rm -rf ~/.cache/salesforce-docs`

## 📝 Logging

Los logs se guardan en:
- **Pantalla:** Output en tiempo real
- **Archivo:** `~/.cache/salesforce-docs/scraper.log`

Ver logs en tiempo real:

```bash
tail -f ~/.cache/salesforce-docs/scraper.log
```

## ⚡ Rendimiento

- **Velocidad:** ~1-2 segundos por página
- **Renderizado JS:** Playwright espera a que cargue completamente
- **Formato:** Conversión automática HTML → Markdown
- **Concurrencia:** Batches de 5 páginas simultáneas

## 🎓 Casos de Uso

1. **Backup local** - Mantén una copia de toda la documentación
2. **Análisis offline** - Trabaja sin conexión a internet
3. **RAG (Retrieval-Augmented Generation)** - Usa con LLMs
4. **Knowledge Base** - Crea tu base de conocimiento personal
5. **Auditoría** - Verifica cambios en la documentación

## 🔐 Privacidad

- No necesita credenciales
- Descarga solo documentación pública
- Se guarda localmente en tu máquina
- Sin envío de datos a servidores externos

## 📄 Licencia

MIT - Libre para uso personal y comercial

## 🤝 Contribuciones

¿Ideas para mejorar? Puedes:

1. Agregar más secciones de Salesforce
2. Mejorar la deduplicación
3. Optimizar la conversión Markdown
4. Agregar búsqueda en local
5. Crear visualizaciones

---

**Creado con ❤️ usando webRenderCraw MCP**

Para más información sobre el MCP, ver: [README.md](README.md)

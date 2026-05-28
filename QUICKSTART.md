#!/bin/bash

# webRenderCraw MCP - Quick Start Guide
# This file demonstrates basic usage of the webRenderCraw-mcp

cat << 'EOF'

╔════════════════════════════════════════════════════════════════════════════╗
║                    webRenderCraw MCP - QUICK START GUIDE                      ║
╚════════════════════════════════════════════════════════════════════════════╝

Este archivo te muestra cómo usar el webRenderCraw-mcp una vez instalado.

═════════════════════════════════════════════════════════════════════════════
 1️⃣  INSTALACIÓN INICIAL
═════════════════════════════════════════════════════════════════════════════

a) Opción más rápida (Bash):
   cd /Users/cmaltese/claude/webRenderCraw-mcp
   ./install.sh

b) Opción multiplataforma (Python):
   python3 /Users/cmaltese/claude/webRenderCraw-mcp/install.py

c) Manual (paso a paso):
   pip install -e /Users/cmaltese/claude/webRenderCraw-mcp
   python3 -m playwright install chromium
   # Edita ~/.cursor/mcp-config.json manualmente

⏳ La instalación tarda 2-5 minutos (descarga Chromium browser).

═════════════════════════════════════════════════════════════════════════════
 2️⃣  REINICIAR CURSOR
═════════════════════════════════════════════════════════════════════════════

Después de instalar:

   ⌘Q  (Cierra Cursor completamente)
   Vuelve a abrir Cursor

Las herramientas estarán disponibles automáticamente en Cursor Agent.

═════════════════════════════════════════════════════════════════════════════
 3️⃣  USAR LAS HERRAMIENTAS EN CURSOR AGENT
═════════════════════════════════════════════════════════════════════════════

Las 3 herramientas disponibles son:

┌─ fetch_page(url) ──────────────────────────────────────────────────────┐
│ Obtiene el contenido de UNA página en Markdown limpio                   │
│                                                                         │
│ Uso:                                                                    │
│   resultado = await fetch_page("https://example.com/docs")             │
│                                                                         │
│ Retorna:                                                                │
│   {                                                                     │
│     "url": "https://example.com/docs",                                │
│     "title": "Documentation",                                          │
│     "markdown": "# Documentation\n\n..."                              │
│   }                                                                     │
│                                                                         │
│ Ideal para:                                                             │
│   • Obtener contenido de una página específica                         │
│   • Investigar un sitio web particular                                │
│   • Análisis de contenido individual                                   │
└─────────────────────────────────────────────────────────────────────────┘

┌─ crawl_docs(url, max_pages=50) ────────────────────────────────────────┐
│ Rastrea un SITIO DE DOCUMENTACIÓN completo usando menús laterales      │
│                                                                         │
│ Uso:                                                                    │
│   resultados = await crawl_docs(                                       │
│       "https://docs.example.com",                                     │
│       max_pages=100  # opcional                                        │
│   )                                                                     │
│                                                                         │
│ Retorna:                                                                │
│   [                                                                     │
│     {"url": "...", "title": "...", "markdown": "..."},                │
│     {"url": "...", "title": "...", "markdown": "..."},                │
│     ...                                                                 │
│   ]                                                                     │
│                                                                         │
│ Ideal para:                                                             │
│   • Documentación oficial (Salesforce, React, Django, etc.)           │
│   • Sitios con sidebar/nav clara                                       │
│   • Knowledge bases organizadas                                        │
│   • Hasta ~100 páginas                                                 │
└─────────────────────────────────────────────────────────────────────────┘

┌─ crawl_site(url, max_pages=50) ────────────────────────────────────────┐
│ Rastrea RECURSIVAMENTE un sitio web COMPLETO (BFS - breadth-first)    │
│                                                                         │
│ Uso:                                                                    │
│   resultados = await crawl_site(                                       │
│       "https://example.com",                                          │
│       max_pages=200  # opcional                                        │
│   )                                                                     │
│                                                                         │
│ Retorna:                                                                │
│   [                                                                     │
│     {"url": "...", "title": "...", "markdown": "..."},                │
│   ]                                                                     │
│                                                                         │
│ Ideal para:                                                             │
│   • Exploración exhaustiva de sitios                                   │
│   • Análisis de competencia                                           │
│   • Indexación de contenido                                           │
│   • Scraping completo                                                  │
│                                                                         │
│ Nota: Respeta mismo dominio (origin), salta binarios (.pdf, etc.)     │
└─────────────────────────────────────────────────────────────────────────┘

═════════════════════════════════════════════════════════════════════════════
 4️⃣  EJEMPLOS DE USO EN CURSOR
═════════════════════════════════════════════════════════════════════════════

Ejemplo 1: Obtener documentación de React
────────────────────────────────────────────
  Por favor, usa fetch_page para obtener la documentación de React
  desde https://react.dev/learn
  
  → Cursor Agent usará la herramienta automáticamente

Ejemplo 2: Analizar toda la documentación de Stripe
──────────────────────────────────────────────────────
  Rastrea toda la documentación de API de Stripe y resúmeme los endpoints
  
  → Cursor usará crawl_docs o crawl_site según sea necesario

Ejemplo 3: Comparar dos sitios web
────────────────────────────────────
  Rastrea www.site1.com y www.site2.com y compara su contenido
  
  → Cursor ejecutará crawl_site en ambos

═════════════════════════════════════════════════════════════════════════════
 5️⃣  COMANDOS ÚTILES
═════════════════════════════════════════════════════════════════════════════

Verificar instalación:
  cd /Users/cmaltese/claude/webRenderCraw-mcp
  ./verify.sh

Ejecutar en modo desarrollo local:
  ./run-dev.py

Desinstalar:
  ./uninstall.sh

Leer documentación:
  cat README.md      # Completa
  cat INSTALL.md     # Instalación y troubleshooting
  cat MCP_CONFIG_GUIDE.md  # Configuración

═════════════════════════════════════════════════════════════════════════════
 6️⃣  SOLUCIÓN DE PROBLEMAS
═════════════════════════════════════════════════════════════════════════════

❌ "Las herramientas no aparecen en Cursor"
   → Reinicia Cursor completamente (⌘Q y reabre)
   → Ejecuta: ./verify.sh

❌ "webRenderCraw-mcp: command not found"
   → Reinstala: pip install -e /Users/cmaltese/claude/webRenderCraw-mcp
   → Actualiza PATH: export PATH="$HOME/.local/bin:$PATH"

❌ "ModuleNotFoundError: No module named 'mcp'"
   → Reinstala: pip install -e /Users/cmaltese/claude/webRenderCraw-mcp

❌ "Playwright browsers not found"
   → Instala: python3 -m playwright install chromium

❌ "Timeout fetching page"
   → Aumenta timeout en webRenderCraw-mcp.conf
   → O espera a que la página cargue

═════════════════════════════════════════════════════════════════════════════
 7️⃣  CONFIGURACIÓN AVANZADA
═════════════════════════════════════════════════════════════════════════════

Ver: MCP_CONFIG_GUIDE.md

Opciones comunes:
  • Aumentar max_pages (hasta 500)
  • Cambiar timeout de carga
  • Ajustar tamaño de viewport
  • Configurar User-Agent

═════════════════════════════════════════════════════════════════════════════
 ✨ PRÓXIMOS PASOS
═════════════════════════════════════════════════════════════════════════════

1. Ejecuta el instalador:    ./install.sh
2. Espera a que termine
3. Reinicia Cursor IDE
4. ¡Empieza a usar!

═════════════════════════════════════════════════════════════════════════════

¿Preguntas?
-----------
Lee INSTALL.md para solución de problemas detallada.

¡Feliz scraping! 🕷️

EOF

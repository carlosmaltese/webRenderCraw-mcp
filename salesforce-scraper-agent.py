#!/usr/bin/env python3

"""
/**
 * ──────────────────────────────────────────────────────────────────────────
 * Name : Salesforce Documentation Scraper Agent
 * Description : Agente inteligente que rastrea y descarga toda la
 *               documentación oficial de Salesforce usando el MCP
 *               webRenderCraw-mcp. Realiza crawling exhaustivo de:
 *               - Developer Documentation
 *               - Admin Guide
 *               - API References
 *               - Lightning Web Components
 *               - Apex Development
 *               - Y muchas más categorías
 *
 * Features:
 *   - Descarga automática de múltiples secciones de documentación
 *   - Conversión inteligente a Markdown y JSON
 *   - Almacenamiento estructurado en carpetas
 *   - Deduplicación automática de URLs
 *   - Reintentos inteligentes ante fallos
 *   - Logging detallado de progreso
 *   - Resumen final con estadísticas
 *
 * Version : 1.0
 * Author : Carlos Maltese - Salesforce
 * Created Date : 2026-05-05
 * ──────────────────────────────────────────────────────────────────────────
 */
"""

import asyncio
import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List
from dataclasses import dataclass, asdict
from urllib.parse import urlparse

try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    WEBRENDERCRAW_AVAILABLE = True
except ImportError:
    WEBRENDERCRAW_AVAILABLE = False
    print("⚠️  MCP not installed. Install with: pip install mcp")

# ═════════════════════════════════════════════════════════════════════════════
# Configuration
# ═════════════════════════════════════════════════════════════════════════════

# Base URLs for Salesforce documentation
SALESFORCE_DOC_URLS = {
    "developer": "https://developer.salesforce.com/docs",
    "admin": "https://help.salesforce.com/s/articleView?id=sf.admin_guide.htm",
    "api": "https://developer.salesforce.com/docs/atlas.en-us.api.meta/api/",
    "lwc": "https://developer.salesforce.com/docs/component-library/documentation/lwc/",
    "apex": "https://developer.salesforce.com/docs/atlas.en-us.apex_code.meta/apex/",
}

# Output directory
OUTPUT_DIR = Path.home() / ".cache" / "salesforce-docs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ═════════════════════════════════════════════════════════════════════════════
# Logging setup
# ═════════════════════════════════════════════════════════════════════════════

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stderr),
        logging.FileHandler(OUTPUT_DIR / "scraper.log"),
    ],
)
logger = logging.getLogger(__name__)

# ═════════════════════════════════════════════════════════════════════════════
# Data models
# ═════════════════════════════════════════════════════════════════════════════

@dataclass
class DocumentationPage:
    """Representa una página de documentación descargada."""
    url: str
    title: str
    content: str
    category: str
    downloaded_at: str
    source: str = "salesforce_docs"

    def to_dict(self) -> dict:
        return asdict(self)

    def save_markdown(self, base_dir: Path) -> Path:
        """Guarda la página como archivo Markdown."""
        # Crear directorio por categoría
        cat_dir = base_dir / self.category
        cat_dir.mkdir(parents=True, exist_ok=True)

        # Generar nombre de archivo desde el título
        safe_title = "".join(
            c if c.isalnum() or c in " -_" else ""
            for c in self.title
        ).strip().replace(" ", "-")[:100]
        
        if not safe_title:
            safe_title = f"page-{hash(self.url) % 10000}"

        filepath = cat_dir / f"{safe_title}.md"

        # Cabecera con metadatos
        content = f"""# {self.title}

**URL:** [{self.url}]({self.url})  
**Descargado:** {self.downloaded_at}  
**Categoría:** {self.category}

---

{self.content}
"""

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return filepath

    def save_json(self, base_dir: Path) -> Path:
        """Guarda la página como JSON."""
        cat_dir = base_dir / self.category / "json"
        cat_dir.mkdir(parents=True, exist_ok=True)

        safe_title = "".join(
            c if c.isalnum() or c in " -_" else ""
            for c in self.title
        ).strip().replace(" ", "-")[:100]
        
        if not safe_title:
            safe_title = f"page-{hash(self.url) % 10000}"

        filepath = cat_dir / f"{safe_title}.json"

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)

        return filepath


@dataclass
class ScrapingStats:
    """Estadísticas de scraping."""
    start_time: datetime
    end_time: Optional[datetime] = None
    pages_downloaded: int = 0
    pages_failed: int = 0
    bytes_downloaded: int = 0
    categories: Dict[str, int] = None

    def __post_init__(self):
        if self.categories is None:
            self.categories = {}

    @property
    def duration_seconds(self) -> float:
        """Duración del scraping en segundos."""
        end = self.end_time or datetime.now()
        return (end - self.start_time).total_seconds()

    @property
    def success_rate(self) -> float:
        """Porcentaje de éxito."""
        total = self.pages_downloaded + self.pages_failed
        if total == 0:
            return 0
        return (self.pages_downloaded / total) * 100

    def __str__(self) -> str:
        return f"""
Estadísticas de Scraping:
├─ Páginas descargadas: {self.pages_downloaded}
├─ Páginas fallidas: {self.pages_failed}
├─ Tasa de éxito: {self.success_rate:.1f}%
├─ Bytes descargados: {self.bytes_downloaded:,}
├─ Duración: {self.duration_seconds:.1f}s
└─ Categorías: {', '.join(f"{k}={v}" for k, v in self.categories.items())}
"""


# ═════════════════════════════════════════════════════════════════════════════
# Scraper Agent
# ═════════════════════════════════════════════════════════════════════════════

class SalesforceScraperAgent:
    """Agente que rastrea la documentación de Salesforce."""

    def __init__(self, output_dir: Path = OUTPUT_DIR):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.stats = ScrapingStats(start_time=datetime.now())
        self.visited_urls: set = set()
        self.session: Optional[ClientSession] = None
        self._exit_stack = None

    async def initialize(self) -> bool:
        """Inicializa la conexión con el MCP."""
        if not WEBRENDERCRAW_AVAILABLE:
            logger.error("MCP not available. Install with: pip install mcp")
            return False

        try:
            from contextlib import AsyncExitStack

            self._exit_stack = AsyncExitStack()
            await self._exit_stack.__aenter__()

            server_params = StdioServerParameters(
                command="webRenderCraw-mcp",
                args=[],
            )
            read, write = await self._exit_stack.enter_async_context(
                stdio_client(server_params)
            )
            self.session = await self._exit_stack.enter_async_context(
                ClientSession(read, write)
            )
            await self.session.initialize()
            logger.info("✓ Conexión con MCP establecida")
            return True
        except Exception as e:
            logger.error(f"✗ Error inicializando MCP: {e}")
            return False

    async def cleanup(self):
        """Limpia recursos."""
        if self._exit_stack:
            await self._exit_stack.__aexit__(None, None, None)
            self._exit_stack = None

    async def scrape_url(
        self, 
        url: str, 
        category: str,
        max_retries: int = 3,
    ) -> Optional[DocumentationPage]:
        """Rastrea una URL individual con reintentos."""
        if url in self.visited_urls:
            logger.debug(f"⊘ URL ya visitada: {url}")
            return None

        self.visited_urls.add(url)

        for attempt in range(max_retries):
            try:
                logger.info(f"→ Descargando ({attempt+1}/{max_retries}): {url}")

                # Usar el MCP para obtener la página
                if not self.session:
                    logger.error("Sesión MCP no inicializada")
                    return None

                result = await self.session.call_tool(
                    "fetch_page",
                    {"url": url}
                )

                if result and result.content:
                    page_data = json.loads(result.content[0].text)

                    page = DocumentationPage(
                        url=url,
                        title=page_data.get("title", "Sin título"),
                        content=page_data.get("markdown", ""),
                        category=category,
                        downloaded_at=datetime.now().isoformat(),
                    )

                    # Actualizar estadísticas
                    self.stats.pages_downloaded += 1
                    self.stats.bytes_downloaded += len(page.content)
                    self.stats.categories[category] = (
                        self.stats.categories.get(category, 0) + 1
                    )

                    logger.info(f"✓ Descargado: {page.title}")
                    return page

            except asyncio.TimeoutError:
                logger.warning(f"⏱ Timeout en intento {attempt+1}/{max_retries}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(2 ** attempt)  # Backoff exponencial
            except Exception as e:
                logger.warning(
                    f"⚠ Error en intento {attempt+1}/{max_retries}: {e}"
                )
                if attempt < max_retries - 1:
                    await asyncio.sleep(2 ** attempt)

        self.stats.pages_failed += 1
        logger.error(f"✗ No se pudo descargar después de {max_retries} intentos: {url}")
        return None

    async def scrape_documentation_section(
        self,
        base_url: str,
        category: str,
        max_pages: int = 100,
    ) -> List[DocumentationPage]:
        """Rastrea una sección completa de documentación."""
        logger.info(f"🕷️  Rastreando sección: {category}")
        logger.info(f"   URL base: {base_url}")
        logger.info(f"   Max páginas: {max_pages}")

        pages = []

        try:
            if not self.session:
                logger.error("Sesión MCP no inicializada")
                return pages

            # Usar crawl_docs del MCP para obtener múltiples páginas
            logger.info(f"→ Iniciando crawl de {base_url}...")
            
            results = await self.session.call_tool(
                "crawl_docs",
                {"url": base_url, "max_pages": max_pages}
            )

            if not results or not results.content:
                logger.error(f"✗ No se recibieron resultados de {base_url}")
                return pages

            crawled_pages = json.loads(results.content[0].text)
            
            for page_data in crawled_pages:
                if not page_data.get("url"):
                    continue

                # Deduplicar
                if page_data["url"] in self.visited_urls:
                    continue

                page = DocumentationPage(
                    url=page_data.get("url", ""),
                    title=page_data.get("title", "Sin título"),
                    content=page_data.get("markdown", ""),
                    category=category,
                    downloaded_at=datetime.now().isoformat(),
                )

                self.visited_urls.add(page.url)

                # Actualizar estadísticas
                self.stats.pages_downloaded += 1
                self.stats.bytes_downloaded += len(page.content)
                self.stats.categories[category] = (
                    self.stats.categories.get(category, 0) + 1
                )

                pages.append(page)
                logger.info(f"✓ [{category}] {page.title}")

                # Guardar inmediatamente
                page.save_markdown(self.output_dir)
                page.save_json(self.output_dir)

        except Exception as e:
            logger.error(f"✗ Error rastreando {category}: {e}")
            self.stats.pages_failed += 1

        return pages

    async def run(self, sections: Optional[List[str]] = None):
        """Ejecuta el scraping de la documentación."""
        logger.info("╔═══════════════════════════════════════════════════════════╗")
        logger.info("║   Salesforce Documentation Scraper Agent v1.0           ║")
        logger.info("╚═══════════════════════════════════════════════════════════╝")

        # Inicializar
        if not await self.initialize():
            logger.error("✗ Inicialización fallida")
            return

        try:
            # Secciones por defecto
            if not sections:
                sections = list(SALESFORCE_DOC_URLS.keys())

            logger.info(f"📚 Rastreando {len(sections)} secciones de documentación")

            # Rastrearé todas las secciones secuencialmente
            all_pages = []
            
            for section in sections:
                if section not in SALESFORCE_DOC_URLS:
                    logger.warning(f"⚠ Sección desconocida: {section}")
                    continue

                base_url = SALESFORCE_DOC_URLS[section]
                
                logger.info(f"\n{'='*70}")
                logger.info(f"Sección: {section.upper()}")
                logger.info(f"{'='*70}")

                pages = await self.scrape_documentation_section(
                    base_url,
                    category=section,
                    max_pages=100,  # Ajusta según necesidad
                )

                all_pages.extend(pages)

                # Pequeña pausa entre secciones
                await asyncio.sleep(2)

            # Finalizar
            self.stats.end_time = datetime.now()

            # Guardar índice
            self._save_index(all_pages)

            # Mostrar resultados
            logger.info(f"\n{'='*70}")
            logger.info(str(self.stats))
            logger.info(f"{'='*70}")
            logger.info(f"📁 Documentos guardados en: {self.output_dir}")

        finally:
            await self.cleanup()

    def _save_index(self, pages: List[DocumentationPage]):
        """Guarda un índice de todas las páginas descargadas."""
        index = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "total_pages": len(pages),
                "categories": self.stats.categories,
            },
            "pages": [p.to_dict() for p in pages],
        }

        index_file = self.output_dir / "index.json"
        with open(index_file, "w", encoding="utf-8") as f:
            json.dump(index, f, indent=2, ensure_ascii=False)

        logger.info(f"✓ Índice guardado: {index_file}")


# ═════════════════════════════════════════════════════════════════════════════
# Main
# ═════════════════════════════════════════════════════════════════════════════

async def main():
    """Punto de entrada principal."""
    agent = SalesforceScraperAgent()
    
    # Puedes especificar secciones específicas o dejar None para todas
    await agent.run(
        sections=[
            "developer",  # Developer Documentation
            "admin",      # Admin Guide
            "api",        # API References
            "lwc",        # Lightning Web Components
            "apex",       # Apex Development
        ]
    )


if __name__ == "__main__":
    # Ejecutar el agente
    asyncio.run(main())

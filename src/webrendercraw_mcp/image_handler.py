"""
/**
 * ──────────────────────────────────────────────────────────────────────────
 * Name : Image Handler
 * Description : Descarga y gestiona imágenes de documentación web.
 *               Descarga automáticamente las imágenes referenciadas en
 *               Markdown y actualiza los enlaces a referencias locales.
 *
 * Features:
 *   - Descarga automática de imágenes
 *   - Detección de URLs de imágenes en Markdown
 *   - Reemplazo de URLs remotas por referencias locales
 *   - Caché de imágenes descargadas
 *   - Manejo de diferentes formatos (PNG, JPG, GIF, SVG, etc.)
 *   - Reintentos automáticos
 *
 * Version : 1.0
 * Author : Carlos Maltese - Salesforce
 * Created Date : 2026-05-05
 * ──────────────────────────────────────────────────────────────────────────
 */
"""

import logging
import re
import time
from pathlib import Path
from typing import Dict, Tuple
from urllib.parse import urljoin
from urllib.request import urlopen, Request

logger = logging.getLogger(__name__)


class ImageHandler:
    """Descarga y gestiona imágenes de Markdown."""

    def __init__(self, output_dir: Path):
        """Inicializa el gestor de imágenes."""
        self.output_dir = output_dir
        self.images_dir = output_dir / "images"
        self.images_dir.mkdir(parents=True, exist_ok=True)
        self.downloaded_images: Dict[str, str] = {}

    def extract_image_urls(self, markdown: str, base_url: str) -> list:
        """Extrae URLs de imágenes del Markdown."""
        # Patrón: ![alt](url)
        pattern = r'!\[([^\]]*)\]\(([^\)]+)\)'
        matches = re.findall(pattern, markdown)

        image_urls = []
        for alt_text, img_url in matches:
            # Convertir URLs relativas a absolutas
            if not img_url.startswith("http"):
                img_url = urljoin(base_url, img_url)

            image_urls.append((alt_text, img_url))

        return image_urls

    def download_image(self, img_url: str, max_retries: int = 3) -> str | None:
        """Descarga una imagen y retorna el nombre local."""
        if img_url in self.downloaded_images:
            return self.downloaded_images[img_url]

        for attempt in range(max_retries):
            try:
                logger.debug(f"Descargando imagen (intento {attempt + 1}): {img_url}")

                req = Request(img_url, headers={"User-Agent": "Mozilla/5.0"})
                with urlopen(req, timeout=15) as response:
                    img_data = response.read()

                    # Obtener nombre de archivo
                    img_name = img_url.split("/")[-1].split("?")[0]
                    if not img_name or "." not in img_name:
                        # Deducir extensión del content-type
                        content_type = response.headers.get("Content-Type", "")
                        if "png" in content_type:
                            img_name = f"image_{len(self.downloaded_images)}.png"
                        elif "jpeg" in content_type or "jpg" in content_type:
                            img_name = f"image_{len(self.downloaded_images)}.jpg"
                        elif "gif" in content_type:
                            img_name = f"image_{len(self.downloaded_images)}.gif"
                        elif "svg" in content_type:
                            img_name = f"image_{len(self.downloaded_images)}.svg"
                        else:
                            img_name = f"image_{len(self.downloaded_images)}.png"

                    # Guardar imagen
                    img_path = self.images_dir / img_name
                    with open(img_path, "wb") as f:
                        f.write(img_data)

                    logger.info(f"✓ Imagen descargada: {img_name} ({len(img_data) / 1024:.1f}KB)")
                    self.downloaded_images[img_url] = img_name
                    return img_name

            except Exception as e:
                logger.warning(f"Error descargando imagen (intento {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)

        logger.error(f"✗ No se pudo descargar imagen después de {max_retries} intentos: {img_url}")
        return None

    def update_markdown_with_local_images(self, markdown: str, base_url: str) -> Tuple[str, int]:
        """Actualiza Markdown para usar imágenes locales."""
        image_urls = self.extract_image_urls(markdown, base_url)

        updated_markdown = markdown
        images_downloaded = 0

        for alt_text, img_url in image_urls:
            # Descargar imagen
            local_name = self.download_image(img_url)

            if local_name:
                # Reemplazar en Markdown
                old_pattern = f"![{alt_text}]({img_url})"
                new_pattern = f"![{alt_text}](./images/{local_name})"

                updated_markdown = updated_markdown.replace(old_pattern, new_pattern)
                images_downloaded += 1

                logger.debug(f"Actualizado: {img_url} → ./images/{local_name}")

        return updated_markdown, images_downloaded


async def process_markdown_images(
    markdown: str,
    base_url: str,
    output_dir: Path,
) -> Tuple[str, int]:
    """
    Procesa un Markdown para descargar y actualizar referencias de imágenes.

    Args:
        markdown: Contenido Markdown
        base_url: URL base para resolver URLs relativas
        output_dir: Directorio de salida

    Returns:
        Tupla con (markdown_actualizado, num_imagenes_descargadas)
    """
    handler = ImageHandler(output_dir)
    return handler.update_markdown_with_local_images(markdown, base_url)

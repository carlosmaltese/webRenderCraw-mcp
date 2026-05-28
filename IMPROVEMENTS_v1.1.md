# MCP webRenderCraw - Mejoras v1.1

**Fecha:** 2026-05-05

## 🎉 Nuevas Características

### ✨ Herramientas Mejoradas

Se han agregado dos nuevas herramientas al MCP que incluyen descarga automática de imágenes:

#### 1. `fetch_page_with_images`

Descarga una página web con todas sus imágenes incrustadas automáticamente.

**Parámetros:**
- `url` (string) - URL a descargar
- `download_images` (boolean, optional) - Descargar imágenes (default: true)
- `output_dir` (string, optional) - Directorio de salida para imágenes

**Retorna:**
```json
{
  "url": "https://...",
  "title": "Página",
  "markdown": "# Contenido con ![imagen](./images/file.png)",
  "images_count": 3,
  "output_dir": "/path/to/images"
}
```

**Ejemplo en Cursor:**
```
"Descarga la página de React con todas sus imágenes"
```

---

#### 2. `crawl_docs_with_images`

Rastrea una sección de documentación completa con imágenes incluidas.

**Parámetros:**
- `url` (string) - URL base de la documentación
- `max_pages` (integer, optional) - Máximo de páginas (default: 50)
- `download_images` (boolean, optional) - Descargar imágenes (default: true)
- `output_dir` (string, optional) - Directorio de salida
- `include_all_sidebar` (boolean, optional) - Descargar todo el sidebar (default: false)

**Retorna:**
```json
[
  {
    "url": "https://...",
    "title": "Página",
    "markdown": "# Contenido con imágenes locales",
    "images_count": 2
  },
  ...
]
```

**Ejemplo en Cursor:**
```
"Rastrea toda la documentación de Salesforce Messaging In-App 
con todas las imágenes incluidas"
```

---

### 🖼️ Características de Descarga de Imágenes

#### Gestión Automática de Imágenes

- **Detección:** Encuentra automáticamente todas las referencias de imágenes en Markdown
- **Descarga:** Descarga las imágenes de URLs remotas (con reintentos)
- **Almacenamiento:** Guarda en `./images/` de forma local
- **Actualización:** Reemplaza URLs remotas por referencias locales
- **Soporte:** PNG, JPG, GIF, SVG, WebP, etc.

#### Estructura de Salida

```
output_dir/
├── page1.md           (Markdown con referencias locales)
├── page2.md
├── page3.md
└── images/
    ├── image1.png     (Descargadas automáticamente)
    ├── image2.jpg
    └── image3.svg
```

#### Referencias Markdown

**Antes:**
```markdown
![Alt Text](https://example.com/images/photo.png)
```

**Después:**
```markdown
![Alt Text](./images/photo.png)
```

---

### 🔄 Flujo de Trabajo Mejorado

#### Paso 1: Descargar con Imágenes
```
Usuario: "Descarga la documentación de X con imágenes"
    ↓
MCP: "¿Quieres descargar todas las páginas del sidebar?"
    ↓
Usuario: "Sí"
    ↓
MCP: Descarga todas las páginas + imágenes
```

#### Paso 2: Contenido Listo Offline
```
Archivos generados:
- Markdown completo con imágenes locales
- Imágenes descargadas
- Metadatos JSON
- Índice completo
```

#### Paso 3: Uso Offline
```
- Leer documentación sin internet
- Ver imágenes incrustadas
- Compartir carpeta completa
- Usar con herramientas de conversión (PDF, HTML, etc.)
```

---

### 📊 Módulos Nuevos

#### `image_handler.py`

Nueva clase `ImageHandler` que gestiona:

- **Extracción de URLs:** Detecta imágenes en Markdown usando regex
- **Descarga:** Obtiene imágenes con reintentos automáticos
- **Caché:** Evita descargar la misma imagen dos veces
- **Actualización:** Reemplaza URLs remotas por locales

**Uso interno:**
```python
handler = ImageHandler(output_dir)
markdown, count = handler.update_markdown_with_local_images(
    markdown_content, 
    base_url
)
```

---

### 🚀 Mejoras en el Crawler

#### `crawler.py` Actualizado

- Tipo `PageResult` ahora incluye `images_downloaded`
- Importaciones de `urllib` para descarga de imágenes
- Mejor manejo de rutas relativas

#### Mejor Detección de Sidebar

Las nuevas herramientas incluyen parámetro `include_all_sidebar` que:
- Detecta automáticamente elementos de navegación
- Ofrece opción de descargar todo el menú
- Rastrea todas las páginas del sidebar

---

### 💡 Ejemplos de Uso

#### Ejemplo 1: Una Página con Imágenes

```
En Cursor Agent:
"Obtén la documentación de Getting Started desde 
https://developer.salesforce.com/docs/service/messaging-in-app/guide/introduction.html 
con todas sus imágenes"

Resultado:
- introduction.md (con referencias locales)
- images/messaging-effort-vs-customize.png (1.5MB)
- images/messaging-ios-device-small.png (373KB)
```

#### Ejemplo 2: Documentación Completa

```
En Cursor Agent:
"Rastrea toda la sección de Messaging In-App de Salesforce 
y descarga todas las imágenes, incluyendo todo el sidebar"

Resultado:
- 9 archivos .md (con imágenes locales)
- 4 imágenes descargadas (2.16MB)
- index.json (índice completo)
- Todo offline y listo para usar
```

---

### 🔧 Configuración

#### Variables de Entorno (opcional)

```bash
# Directorio por defecto para descargas
export WEBRENDERCRAW_OUTPUT_DIR="/mi/ruta/personalizada"

# Timeout para descargas de imágenes
export IMAGE_DOWNLOAD_TIMEOUT=15

# Máximo de reintentos
export IMAGE_MAX_RETRIES=3
```

---

### 🎯 Casos de Uso

1. **Backup de Documentación**
   - Descargar y archivar documentación oficial
   - Incluir imágenes para referencia visual

2. **Base de Conocimiento Offline**
   - Crear KB local sin internet
   - Compartir con equipo

3. **RAG/LLM**
   - Usar documentación local con LLMs
   - Indexar con imágenes para búsqueda visual

4. **Conversión de Formatos**
   - Convertir a PDF con imágenes
   - Generar HTML estático
   - Crear ebooks EPUB

5. **Auditoría**
   - Verificar cambios en documentación
   - Comparar versiones
   - Mantener historial visual

---

### 🐛 Mejoras Futuras

- [ ] Descarga paralela de imágenes (mayor velocidad)
- [ ] Compresión automática de imágenes
- [ ] Generación de tabla de contenidos
- [ ] Conversión a PDF nativo
- [ ] Caché persistente de imágenes
- [ ] Support para imágenes base64
- [ ] Detección automática de todos los menús

---

### 📝 Notas de Compatibilidad

- ✅ Compatible con herramientas anteriores (`fetch_page`, `crawl_docs`, `crawl_site`)
- ✅ No requiere cambios en Cursor
- ✅ Funciona offline después de descargar
- ✅ Soporte para formatos de imagen estándar

---

### 🎁 Resumen de Mejoras

| Aspecto | Antes | Después |
|---------|-------|---------|
| Imágenes | Solo URLs remotas | Descargadas localmente |
| Offline | Parcial | Completo |
| Tamaño | Pequeño | Más grande (con imágenes) |
| Dependencias | Ninguna | urllib (incluido) |
| Casos de uso | Lectura | Lectura + distribución + conversión |

---

**Versión:** 1.1  
**Fecha:** 2026-05-05  
**Autor:** Carlos Maltese - Salesforce

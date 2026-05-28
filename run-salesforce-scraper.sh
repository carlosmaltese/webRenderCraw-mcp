#!/bin/bash

###############################################################################
# Salesforce Documentation Scraper
# Purpose: Rascea toda la documentación de Salesforce usando el MCP
###############################################################################

set -e

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_header() {
    echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║  $1${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
}

print_info() {
    echo -e "${BLUE}→ $1${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

# Main
main() {
    print_header "Salesforce Documentation Scraper"
    
    # Verificar que el MCP está instalado
    print_info "Verificando instalación del MCP..."
    
    if ! command -v webRenderCraw-mcp &> /dev/null; then
        echo "✗ webRenderCraw-mcp no está instalado"
        echo ""
        echo "Por favor instala primero:"
        echo "  cd /Users/cmaltese/claude/webRenderCraw-mcp"
        echo "  ./install.sh"
        exit 1
    fi
    
    print_success "MCP encontrado"
    
    # Crear directorio de salida
    CACHE_DIR="$HOME/.cache/salesforce-docs"
    mkdir -p "$CACHE_DIR"
    print_success "Directorio de salida: $CACHE_DIR"
    
    echo ""
    print_header "Configuración de Scraping"
    
    echo "Secciones a rascrear:"
    echo "  1. Developer Documentation"
    echo "  2. Admin Guide"
    echo "  3. API References"
    echo "  4. Lightning Web Components (LWC)"
    echo "  5. Apex Development"
    echo ""
    
    # Ejecutar el agente Python
    print_info "Iniciando agente de scraping..."
    echo ""
    
    python3 << 'PYTHON_SCRIPT'
import asyncio
import sys
sys.path.insert(0, "/Users/cmaltese/claude/webRenderCraw-mcp")

# Importar el agente
exec(open("/Users/cmaltese/claude/webRenderCraw-mcp/salesforce-scraper-agent.py").read())

# Ejecutar
asyncio.run(main())
PYTHON_SCRIPT
    
    echo ""
    print_success "Scraping completado"
    print_info "Documentos guardados en: $CACHE_DIR"
}

main

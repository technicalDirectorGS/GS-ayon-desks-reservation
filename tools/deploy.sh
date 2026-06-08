#!/bin/bash

# Pobranie pierwszego argumentu jako wersji
VERSION=$1

# Zmienne kolorów dla czytelności (odpowiednik ForegroundColor)
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

if [ -z "$VERSION" ]; then
    echo -e "${RED}BŁĄD: Nie podano wersji!${NC}"
    echo -e "${YELLOW}Użycie: ./tools/deploy.sh 1.0.0${NC}"
    exit 1
fi

PACKAGE_FILE="package.py"
INIT_FILE="server/__init__.py"

# ==========================================
# --- 1. Aktualizacja package.py ---
# ==========================================
echo -e "${CYAN}Aktualizacja wersji w $PACKAGE_FILE...${NC}"
# Podmiana tekstu za pomocą GNU sed (standard w Git Bash/WSL)
sed -i -E "s/^version[[:space:]]*=[[:space:]]*.*$/version = \"$VERSION\"/" "$PACKAGE_FILE"


# ==========================================
# --- 2. Aktualizacja server/__init__.py ---
# ==========================================
echo -e "${CYAN}Aktualizacja wersji w $INIT_FILE...${NC}"
sed -i -E "s/^[[:space:]]*version[[:space:]]*=[[:space:]]*.*$/    version = \"$VERSION\"/" "$INIT_FILE"


# ==========================================
# --- 3. Pakowanie Addonu ---
# ==========================================
echo -e "${CYAN}Uruchamianie create_package.py...${NC}"
python ./create_package.py

# Sprawdzenie kodu wyjścia ostatniego polecenia (odpowiednik $LASTEXITCODE)
if [ $? -eq 0 ]; then
    echo -e "${GREEN}SUKCES: Paczka v$VERSION gotowa w folderze /package!${NC}"
else
    echo -e "${RED}BŁĄD: Wystąpił problem podczas pakowania.${NC}"
    exit 1
fi
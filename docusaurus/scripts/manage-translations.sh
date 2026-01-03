#!/bin/bash

# Translation Management Script for ROS 2 Documentation
# This script helps manage English to Urdu translations in Docusaurus

set -e

DOCS_DIR="docs"
I18N_DIR="i18n"
EN_DIR="$I18N_DIR/en/docusaurus-plugin-content-docs/current"
UR_DIR="$I18N_DIR/ur/docusaurus-plugin-content-docs/current"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

usage() {
    cat << EOF
Usage: ./scripts/manage-translations.sh [COMMAND] [OPTIONS]

Commands:
  init-urdu           Initialize Urdu translation structure from English docs
  sync-docs           Sync newly added English docs to Urdu (for translation)
  validate            Validate translation completeness
  status              Show translation status
  help                Show this help message

Examples:
  ./scripts/manage-translations.sh init-urdu
  ./scripts/manage-translations.sh sync-docs
  ./scripts/manage-translations.sh validate
  ./scripts/manage-translations.sh status

EOF
}

init_urdu() {
    echo -e "${YELLOW}Initializing Urdu translation structure...${NC}"

    # Create necessary directories
    mkdir -p "$UR_DIR"

    # Copy English docs to Urdu directory with .urdu suffix for translation
    find "$DOCS_DIR" -name "*.md" -type f | while read -r file; do
        # Get relative path
        rel_path="${file#$DOCS_DIR/}"
        ur_file="$UR_DIR/${rel_path%.md}.ur.md"

        # Create subdirectories if needed
        mkdir -p "$(dirname "$ur_file")"

        if [ ! -f "$ur_file" ]; then
            cp "$file" "$ur_file"
            echo -e "${GREEN}✓${NC} Created $ur_file"
        fi
    done

    echo -e "${GREEN}✅ Urdu structure initialized!${NC}"
}

sync_docs() {
    echo -e "${YELLOW}Syncing newly added English docs to Urdu...${NC}"

    mkdir -p "$UR_DIR"

    find "$DOCS_DIR" -name "*.md" -type f | while read -r file; do
        rel_path="${file#$DOCS_DIR/}"
        ur_file="$UR_DIR/${rel_path%.md}.ur.md"

        mkdir -p "$(dirname "$ur_file")"

        if [ ! -f "$ur_file" ]; then
            cp "$file" "$ur_file"
            echo -e "${YELLOW}→${NC} Synced new doc: $ur_file"
        fi
    done

    echo -e "${GREEN}✅ Sync complete!${NC}"
}

validate() {
    echo -e "${YELLOW}Validating translation completeness...${NC}"

    en_count=$(find "$DOCS_DIR" -name "*.md" -type f | wc -l)
    ur_count=$(find "$UR_DIR" -name "*.ur.md" -type f 2>/dev/null | wc -l)

    echo "English docs: $en_count"
    echo "Urdu docs: $ur_count"

    if [ "$en_count" -eq "$ur_count" ]; then
        echo -e "${GREEN}✅ All English docs have Urdu versions${NC}"
    else
        echo -e "${RED}⚠ Warning: Not all English docs have Urdu versions${NC}"
        echo "Missing: $((en_count - ur_count)) translations"
    fi
}

status() {
    echo -e "${YELLOW}Translation Status Report${NC}"
    echo "================================"

    en_count=$(find "$DOCS_DIR" -name "*.md" -type f | wc -l)
    ur_count=$(find "$UR_DIR" -name "*.ur.md" -type f 2>/dev/null | wc -l || echo 0)

    echo "English documentation files: $en_count"
    echo "Urdu translation files: $ur_count"

    if [ "$ur_count" -gt 0 ]; then
        completion_percent=$((ur_count * 100 / en_count))
        echo "Translation completion: ${completion_percent}%"
    fi

    echo ""
    echo "Missing Urdu translations:"
    find "$DOCS_DIR" -name "*.md" -type f | while read -r file; do
        rel_path="${file#$DOCS_DIR/}"
        ur_file="$UR_DIR/${rel_path%.md}.ur.md"
        if [ ! -f "$ur_file" ]; then
            echo -e "${RED}  ✗${NC} $rel_path"
        fi
    done
}

# Main command handler
case "${1:-help}" in
    init-urdu)
        init_urdu
        ;;
    sync-docs)
        sync_docs
        ;;
    validate)
        validate
        ;;
    status)
        status
        ;;
    help)
        usage
        ;;
    *)
        echo -e "${RED}Unknown command: $1${NC}"
        usage
        exit 1
        ;;
esac

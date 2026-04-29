#!/bin/bash
# zotero-paper-notes - Fetch Zotero items with "ob-note" tag and process them
# Usage: ./fetch-ob-note-items.sh [--dry-run] [--limit N] [--api-key KEY] [--model MODEL]

set -e

ZOTERO_DB="$HOME/Zotero/zotero.sqlite"
ZOTERO_STORAGE="$HOME/Zotero/storage"
OBSIDIAN_BASE="$HOME/Library/Mobile Documents/iCloud~md~obsidian/Documents/JarvisProject"
TEMPLATE_FILE="$OBSIDIAN_BASE/2-Area/Papers/Summary Template.md"
OUTPUT_BASE="$OBSIDIAN_BASE/2-Area/Papers"

DRY_RUN=false
LIMIT=0
API_KEY=""
MODEL="gpt-4o"

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --limit)
            LIMIT="$2"
            shift 2
            ;;
        --api-key)
            API_KEY="$2"
            shift 2
            ;;
        --model)
            MODEL="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Check dependencies
if ! command -v sqlite3 &> /dev/null; then
    echo "Error: sqlite3 not installed"
    exit 1
fi

if [ ! -f "$ZOTERO_DB" ]; then
    echo "Error: Zotero database not found at $ZOTERO_DB"
    exit 1
fi

if [ ! -d "$ZOTERO_STORAGE" ]; then
    echo "Error: Zotero storage directory not found at $ZOTERO_STORAGE"
    exit 1
fi

echo "=== Zotero Paper Notes Workflow ==="
echo "Zotero DB: $ZOTERO_DB"
echo "Template: $TEMPLATE_FILE"
echo "Output Base: $OUTPUT_BASE"
echo "Model: $MODEL"
echo ""

# Function to get title for an item
get_title() {
    local item_key="$1"
    sqlite3 "$ZOTERO_DB" "
    SELECT value FROM itemDataValues 
    WHERE valueID = (
        SELECT valueID FROM itemData 
        WHERE itemID = (SELECT itemID FROM items WHERE key = '$item_key') 
        AND fieldID = 1
    )
    " 2>/dev/null
}

# Function to get collection for an item
get_collection() {
    local item_key="$1"
    sqlite3 "$ZOTERO_DB" "
    SELECT c.collectionName, c.key 
    FROM collections c
    JOIN collectionItems ci ON c.collectionID = ci.collectionID
    JOIN items i ON ci.itemID = i.itemID
    WHERE i.key = '$item_key'
    LIMIT 1;
    " 2>/dev/null
}

# Function to get PDF attachment path
get_attachment() {
    local item_key="$1"
    sqlite3 "$ZOTERO_DB" "
    SELECT ia.path
    FROM itemAttachments ia
    WHERE ia.parentItemID = (SELECT itemID FROM items WHERE key = '$item_key')
    AND ia.contentType = 'application/pdf'
    LIMIT 1;
    " 2>/dev/null
}

# Function to find actual PDF file
find_pdf() {
    local attachment_path="$1"
    # Remove "storage:" prefix
    local filename="${attachment_path#storage:}"
    # Find in storage directory
    find "$ZOTERO_STORAGE" -name "$filename" -type f 2>/dev/null | head -1
}

# Function to get item date
get_date() {
    local item_key="$1"
    sqlite3 "$ZOTERO_DB" "SELECT dateAdded FROM items WHERE key = '$item_key'" 2>/dev/null
}

# Query items with "ob-note" tag
BASE_QUERY="
SELECT DISTINCT items.key
FROM items
JOIN itemTags ON items.itemID = itemTags.itemID
JOIN tags ON itemTags.tagID = tags.tagID
WHERE tags.name LIKE '%ob-note%'
ORDER BY items.dateAdded DESC
"

if [ "$LIMIT" -gt 0 ]; then
    QUERY="$BASE_QUERY LIMIT $LIMIT"
else
    QUERY="$BASE_QUERY"
fi

echo "Fetching items with 'ob-note' tag..."
ITEMS=$(sqlite3 "$ZOTERO_DB" "$QUERY" 2>/dev/null)

if [ -z "$ITEMS" ]; then
    echo "No items found with 'ob-note' tag."
    exit 0
fi

TOTAL=$(echo "$ITEMS" | wc -l | tr -d ' ')
echo "Found $TOTAL items"
echo ""

# Process each item
COUNTER=0
OUTPUT_JSON="[]"

while IFS= read -r item_key; do
    COUNTER=$((COUNTER + 1))
    echo "--- Item $COUNTER/$TOTAL ---"
    
    TITLE=$(get_title "$item_key")
    echo "  Title: $TITLE"
    
    DATE=$(get_date "$item_key")
    echo "  Date: $DATE"
    
    # Get collection - format is "collectionName|collectionKey"
    COLLECTION_INFO=$(get_collection "$item_key")
    if [ -n "$COLLECTION_INFO" ]; then
        COLLECTION_NAME=$(echo "$COLLECTION_INFO" | cut -d'|' -f1)
        COLLECTION_KEY=$(echo "$COLLECTION_INFO" | cut -d'|' -f2)
        echo "  Collection: $COLLECTION_NAME ($COLLECTION_KEY)"
    else
        COLLECTION_NAME=""
        COLLECTION_KEY=""
        echo "  Collection: (none)"
    fi
    
    # Get PDF
    ATTACH=$(get_attachment "$item_key")
    if [ -n "$ATTACH" ]; then
        PDF_PATH=$(find_pdf "$ATTACH")
        if [ -n "$PDF_PATH" ]; then
            echo "  PDF: $PDF_PATH"
            
            if [ "$DRY_RUN" = false ]; then
                # Check if output already exists
                SAFE_TITLE=$(echo "$TITLE" | tr '/' '-' | tr '\\' '-' | tr ':' '-' | tr '*' '-' | tr '?' '-' | tr '"' '-' | tr '<' '-' | tr '>' '-')
                
                if [ -n "$COLLECTION_NAME" ]; then
                    TARGET_DIR="$OUTPUT_BASE/$COLLECTION_NAME"
                else
                    TARGET_DIR="$OUTPUT_BASE"
                fi
                
                OUTPUT_FILE="$TARGET_DIR/${SAFE_TITLE}.md"
                
                if [ -f "$OUTPUT_FILE" ]; then
                    echo "  Status: SKIP (already exists)"
                else
                    echo "  Status: READY to process"
                    echo "  Output: $OUTPUT_FILE"
                fi
            else
                echo "  Status: DRY RUN (would process)"
            fi
        else
            echo "  PDF: (file not found)"
        fi
    else
        echo "  PDF: (none)"
    fi
    echo ""
    
done <<< "$ITEMS"

echo "=== Summary ==="
echo "Total items: $COUNTER"
if [ "$DRY_RUN" = true ]; then
    echo "Mode: DRY RUN (no files created)"
fi

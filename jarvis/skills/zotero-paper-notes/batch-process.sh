#!/bin/bash
# batch-process.sh - 批量处理 Zotero 论文
# Usage: ./batch-process.sh [--model MODEL] [--dry-run]

set -e

ZOTERO_DB="$HOME/Zotero/zotero.sqlite"
ZOTERO_STORAGE="$HOME/Zotero/storage"
OBSIDIAN_BASE="$HOME/Library/Mobile Documents/iCloud~md~obsidian/Documents/JarvisProject"
OUTPUT_BASE="$OBSIDIAN_BASE/2-Area/Papers"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

DRY_RUN=false
MODEL="gpt-4o"

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --dry-run)
            DRY_RUN=true
            shift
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

# Check Codex CLI
if ! command -v codex &> /dev/null; then
    echo "Error: Codex CLI not installed"
    echo "Install: npm install -g @anthropic-ai/codex"
    exit 1
fi

echo "Using Codex CLI for paper processing"

echo "=== Zotero Paper Notes Batch Processor (Codex CLI) ==="
echo "Model: $MODEL"
echo "Dry Run: $DRY_RUN"
echo ""

# Function to get title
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

# Function to get collection
get_collection() {
    local item_key="$1"
    sqlite3 "$ZOTERO_DB" "
    SELECT c.collectionName
    FROM collections c
    JOIN collectionItems ci ON c.collectionID = ci.collectionID
    JOIN items i ON ci.itemID = i.itemID
    WHERE i.key = '$item_key'
    LIMIT 1;
    " 2>/dev/null
}

# Function to get PDF path
get_pdf() {
    local item_key="$1"
    local attach=$(sqlite3 "$ZOTERO_DB" "
    SELECT path FROM itemAttachments
    WHERE parentItemID = (SELECT itemID FROM items WHERE key = '$item_key')
    AND contentType = 'application/pdf'
    LIMIT 1;
    " 2>/dev/null)
    
    if [ -n "$attach" ]; then
        local filename="${attach#storage:}"
        find "$ZOTERO_STORAGE" -name "$filename" -type f 2>/dev/null | head -1
    fi
}

# Query items
echo "Fetching items..."
ITEMS=$(sqlite3 "$ZOTERO_DB" "
SELECT DISTINCT items.key
FROM items
JOIN itemTags ON items.itemID = itemTags.itemID
JOIN tags ON itemTags.tagID = tags.tagID
WHERE tags.name LIKE '%ob-note%'
ORDER BY items.dateAdded DESC
" 2>/dev/null)

if [ -z "$ITEMS" ]; then
    echo "No items found."
    exit 0
fi

TOTAL=$(echo "$ITEMS" | wc -l | tr -d ' ')
echo "Found $TOTAL items"
echo ""

COUNTER=0
SUCCESS=0
FAILED=0

while IFS= read -r item_key; do
    COUNTER=$((COUNTER + 1))
    echo "--- Processing $COUNTER/$TOTAL ---"
    
    TITLE=$(get_title "$item_key")
    COLLECTION=$(get_collection "$item_key")
    PDF_PATH=$(get_pdf "$item_key")
    
    echo "  Title: $TITLE"
    echo "  Collection: ${COLLECTION:-none}"
    
    if [ -z "$PDF_PATH" ]; then
        echo "  Status: SKIP (no PDF)"
        echo ""
        continue
    fi
    echo "  PDF: $PDF_PATH"
    
    # Generate safe filename
    SAFE_TITLE=$(echo "$TITLE" | tr '/' '-' | tr '\\' '-' | tr ':' '-' | tr '*' '-' | tr '?' '-' | tr '"' '-' | tr '<' '-' | tr '>' '-')
    
    # Determine output directory
    if [ -n "$COLLECTION" ]; then
        TARGET_DIR="$OUTPUT_BASE/$COLLECTION"
    else
        TARGET_DIR="$OUTPUT_BASE"
    fi
    
    OUTPUT_FILE="$TARGET_DIR/${SAFE_TITLE}.md"
    
    # Check if already exists
    if [ -f "$OUTPUT_FILE" ]; then
        echo "  Status: SKIP (already exists)"
        echo ""
        continue
    fi
    
    if [ "$DRY_RUN" = true ]; then
        echo "  Status: DRY RUN (would process)"
        echo ""
        continue
    fi
    
    # Create output directory
    mkdir -p "$TARGET_DIR"
    
    # Process with Codex
    echo "  Processing with Codex (model: $MODEL)..."
    
    # Read template
    TEMPLATE=$(cat "$OBSIDIAN_BASE/2-Area/Papers/Summary Template.md")
    
    # Create prompt
    TASK="Read the PDF at: $PDF_PATH

Generate a paper reading note using the following template:

$TEMPLATE

IMPORTANT:
1. Fill in ALL sections with detailed information
2. Data and Method sections should be as detailed as possible
3. Return ONLY the markdown content, no explanation
4. Do NOT include any 'cite' references
5. Write the result to: $OUTPUT_FILE"

    # Create temp output file
    TEMP_OUTPUT="/tmp/codex_output_$$.md"
    
    # Call Codex CLI with the PDF as image
    # Using -i for PDF and -o for output
    codex exec -m "$MODEL" "$TASK" -o "$TEMP_OUTPUT" 2>&1 || true
    
    # Read output
    if [ -f "$TEMP_OUTPUT" ]; then
        CONTENT=$(cat "$TEMP_OUTPUT")
        rm -f "$TEMP_OUTPUT"
        
        if [ -n "$CONTENT" ] && ! echo "$CONTENT" | grep -qi "error"; then
            # Write output
            echo "$CONTENT" > "$OUTPUT_FILE"
            echo "  Status: SUCCESS"
            echo "  Output: $OUTPUT_FILE"
            SUCCESS=$((SUCCESS + 1))
        else
            echo "  Status: FAILED"
            echo "  Error: Empty or invalid response"
            FAILED=$((FAILED + 1))
        fi
    else
        echo "  Status: FAILED"
        echo "  Error: No output file created"
        FAILED=$((FAILED + 1))
    fi
    
    echo ""
    
    # Rate limit: wait 5 seconds between requests
    sleep 5
    
done <<< "$ITEMS"

echo "=== Summary ==="
echo "Total: $COUNTER"
echo "Success: $SUCCESS"
echo "Failed: $FAILED"

#!/bin/bash
# process-paper.sh - 使用 GPT-4 处理单篇论文
# Usage: ./process-paper.sh <pdf_path> <title> <collection> <output_path> <api_key> [model]

set -e

PDF_PATH="$1"
TITLE="$2"
COLLECTION="$3"
OUTPUT_PATH="$4"
API_KEY="$5"
MODEL="${6:-gpt-4o}"
TEMPLATE_PATH="$HOME/Library/Mobile Documents/iCloud~md~obsidian/Documents/JarvisProject/2-Area/Papers/Summary Template.md"

if [ -z "$PDF_PATH" ] || [ -z "$TITLE" ] || [ -z "$OUTPUT_PATH" ] || [ -z "$API_KEY" ]; then
    echo "Usage: $0 <pdf_path> <title> <collection> <output_path> <api_key> [model]"
    exit 1
fi

if [ ! -f "$PDF_PATH" ]; then
    echo "Error: PDF not found: $PDF_PATH"
    exit 1
fi

if [ ! -f "$TEMPLATE_PATH" ]; then
    echo "Error: Template not found: $TEMPLATE_PATH"
    exit 1
fi

echo "=== Processing Paper ==="
echo "Title: $TITLE"
echo "PDF: $PDF_PATH"
echo "Output: $OUTPUT_PATH"
echo "Collection: $COLLECTION"
echo ""

# Read template
TEMPLATE=$(cat "$TEMPLATE_PATH")

# Create prompt
PROMPT="Please read the following PDF and generate a paper reading note using the template provided.

TEMPLATE:
$TEMPLATE

IMPORTANT INSTRUCTIONS:
1. Read the PDF carefully
2. Fill in ALL sections of the template with detailed information
3. For the 'Data' section, provide as much detail as possible about datasets, experimental setup, etc.
4. For the 'Method' section, explain the methodology in detail
5. Return ONLY the markdown content, no additional explanation
6. Do NOT include any 'cite' references or self-citations

PDF_PATH: $PDF_PATH"

# Call GPT-4 API
echo "Calling GPT-4 API..."
RESPONSE=$(curl -s https://api.openai.com/v1/chat/completions \
    -H "Authorization: Bearer $API_KEY" \
    -H "Content-Type: application/json" \
    -d "{
        \"model\": \"$MODEL\",
        \"messages\": [
            {
                \"role\": \"user\",
                \"content\": \"$PROMPT\"
            }
        ],
        \"temperature\": 0.7
    }" 2>/dev/null)

# Check for errors
if echo "$RESPONSE" | grep -q '"error"'; then
    echo "Error: API call failed"
    echo "$RESPONSE" | jq -r '.error.message' 2>/dev/null
    exit 1
fi

# Extract content
CONTENT=$(echo "$RESPONSE" | jq -r '.choices[0].message.content' 2>/dev/null)

if [ -z "$CONTENT" ] || [ "$CONTENT" = "null" ]; then
    echo "Error: Failed to extract content from response"
    exit 1
fi

# Remove markdown code blocks if present
CONTENT=$(echo "$CONTENT" | sed '1s/^```markdown//' | sed '$s/```$//')

# Create output directory
mkdir -p "$(dirname "$OUTPUT_PATH")"

# Write output
echo "$CONTENT" > "$OUTPUT_PATH"

echo "=== Done ==="
echo "Output written to: $OUTPUT_PATH"

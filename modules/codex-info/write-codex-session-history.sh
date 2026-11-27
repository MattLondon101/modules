#!/bin/bash

# Define strict output target file path
OUTPUT_FILE="/home/mtx/repos/a-modules/modules/codex-info/session-history.txt"

# Ensure the parent directory exists before logging
mkdir -p "$(dirname "$OUTPUT_FILE")"

# Clear the previous file content if it exists
> "$OUTPUT_FILE"

echo "⏳ Starting Codex session data dynamic text extraction..."

for file in /home/mtx/.codex/sessions/2026/*/*/*.jsonl; do
    [ -f "$file" ] || continue
    {
        echo "=================================================================="
        echo "📄 File: $(basename "$file")"
        
        # Extract any lines mentioning paths, dates, tasks, or summaries dynamically
        grep -E -i '"cwd"|"directory"|"prompt"|"summary"|"task"|"command"' "$file" | head -n 10 || echo "📝 (Raw text or unsummarized session data)"
        echo ""
    } >> "$OUTPUT_FILE"
done

echo "✨ Extraction complete! File compiled at:"
echo "👉 $OUTPUT_FILE"

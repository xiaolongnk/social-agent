#!/bin/bash
# Daily content pipeline: generate → post
# Add to cron: 0 8 * * * /Users/rex/data/xlab/runtime/socialflow/scheduler/daily.sh

set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOG="$ROOT/scheduler/daily.log"
DATE=$(date +%Y-%m-%d)

log() { echo "[$(date '+%H:%M:%S')] $1" | tee -a "$LOG"; }

log "=== Daily run: $DATE ==="

cd "$ROOT"

# Step 1: Generate today's draft if it doesn't exist
DRAFT="$ROOT/content/drafts/$DATE.md"
if [ -f "$DRAFT" ]; then
  log "Draft already exists, skipping generation."
else
  log "Generating draft..."
  python generator/generate.py >> "$LOG" 2>&1
  log "Draft generated: $DRAFT"
fi

# Step 2: Post to 小红书
log "Posting to 小红书..."
python automation/xiaohongshu.py >> "$LOG" 2>&1
log "Done."

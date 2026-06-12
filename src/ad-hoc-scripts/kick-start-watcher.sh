#!/usr/bin/env bash
# Watches /tmp/kick-start for commands, executes them, pipes output to /tmp/kick-start-out.
# Uses .part → mv atomic rename to avoid race conditions on both input and output.
#
# Usage:
#   ./kick-start-watcher.sh
#
# From another shell (or Claude):
#   echo "python3.12 fetch_ticker_data.py MSFT 2>&1 | tee -a /tmp/kick-start-out" > /tmp/kick-start.part && mv /tmp/kick-start{.part,}

KICK="/tmp/kick-start"
OUT="/tmp/kick-start-out"
POLL_INTERVAL=1

rm -f "$KICK" "${KICK}.part" "$OUT" "${OUT}.part"

echo "[watcher] Listening on $KICK — output goes to $OUT"
echo "[watcher] Poll interval: ${POLL_INTERVAL}s"

while true; do
    if [ -s "$KICK" ]; then
        cmd=$(cat "$KICK")
        rm -f "$KICK"

        echo "[watcher] Running: $cmd"

        {
            echo "--- $(date '+%Y-%m-%d %H:%M:%S') ---"
            eval "$cmd" 2>&1
            echo "--- END $(date '+%Y-%m-%d %H:%M:%S') ---"
        } > "${OUT}.part"

        mv "${OUT}.part" "$OUT"

        echo "[watcher] Done."
    fi
    sleep "$POLL_INTERVAL"
done

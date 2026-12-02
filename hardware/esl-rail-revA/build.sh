#!/bin/bash
# Rebuild ESL-RAIL Rev A from scripts/design.py (RAIL_LEN=mm to change the length).
exec "$(dirname "$0")/../common/build.sh" "$(dirname "$0")"

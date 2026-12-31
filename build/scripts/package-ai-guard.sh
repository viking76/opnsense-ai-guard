#!/bin/sh
set -eu

: "${OPNSENSE_PLUGINS_DIR:?OPNSENSE_PLUGINS_DIR is required}"
destination="$OPNSENSE_PLUGINS_DIR/security/ai-guard"
rm -rf "$destination"
mkdir -p "$OPNSENSE_PLUGINS_DIR/security"
cp -R plugins/os-ai-guard "$destination"

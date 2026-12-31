#!/bin/sh
set -eu

: "${OPNSENSE_TOOLS_DIR:=/usr/opnsense/tools}"
: "${OPNSENSE_VERSION:?OPNSENSE_VERSION is required}"

make -C "$OPNSENSE_TOOLS_DIR" update "VERSION=$OPNSENSE_VERSION"

#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
source "${SCRIPT_DIR}/variables.sh"

if [[ "${EUID}" -ne 0 ]]; then
  echo "Error: Please run as root (for example: sudo ./scripts/uninstall.sh)" >&2
  exit 1
fi

echo "Stopping ${UNIT_NAME} (if running)..."
systemctl stop "${UNIT_NAME}" 2>/dev/null || true

echo "Disabling ${UNIT_NAME} (if enabled)..."
systemctl disable "${UNIT_NAME}" 2>/dev/null || true

if [[ -e "${DEST_UNIT_PATH}" || -L "${DEST_UNIT_PATH}" ]]; then
  echo "Removing unit file ${DEST_UNIT_PATH}..."
  rm -f "${DEST_UNIT_PATH}"
fi

if [[ -e "${DEST_BIN_PATH}" || -L "${DEST_BIN_PATH}" ]]; then
  echo "Removing executable ${DEST_BIN_PATH}..."
  rm -f "${DEST_BIN_PATH}"
fi

if [[ -d "${DEST_LIB_DIR}" || -L "${DEST_LIB_DIR}" ]]; then
  echo "Removing module directory ${DEST_LIB_DIR}..."
  rm -rf "${DEST_LIB_DIR}"
fi

echo "Reloading systemd daemon..."
systemctl daemon-reload

echo "Resetting failed state for ${UNIT_NAME}..."
systemctl reset-failed "${UNIT_NAME}" 2>/dev/null || true

if [[ -e "${DEST_CONFIG_PATH}" ]]; then
  echo "Note: Kept configuration file ${DEST_CONFIG_PATH} (remove manually if no longer needed)."
fi

echo "Uninstall complete."

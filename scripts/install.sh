#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
source "${SCRIPT_DIR}/variables.sh"

if [[ "${EUID}" -ne 0 ]]; then
  echo "Error: Please run as root (for example: sudo ./scripts/install.sh)" >&2
  exit 1
fi

echo "Installing Python modules to ${DEST_LIB_DIR}..."
install -d -m 0755 "${DEST_LIB_DIR}"
install -m 0644 "${SRC_LIB_DIR}"/*.py "${DEST_LIB_DIR}/"
chmod 0755 "${DEST_LIB_DIR}/daemon.py"

echo "Installing executable wrapper to ${DEST_BIN_PATH}..."
install -m 0755 "${SRC_BIN_PATH}" "${DEST_BIN_PATH}"
chmod 0755 "${DEST_BIN_PATH}"

if [[ -f "${SRC_CONFIG_PATH}" && ! -e "${DEST_CONFIG_PATH}" ]]; then
  echo "Installing default configuration to ${DEST_CONFIG_PATH}..."
  install -m 0644 "${SRC_CONFIG_PATH}" "${DEST_CONFIG_PATH}"
elif [[ -f "${DEST_CONFIG_PATH}" ]]; then
  echo "Preserving existing configuration at ${DEST_CONFIG_PATH}."
fi

echo "Installing ${UNIT_NAME} to ${DEST_UNIT_PATH}..."
install -m 0644 "${SRC_UNIT_PATH}" "${DEST_UNIT_PATH}"

echo "Reloading systemd daemon..."
systemctl daemon-reload

echo "Installation complete."

#!/usr/bin/env bash

SERVICE_NAME="idle-suspend"
UNIT_NAME="${SERVICE_NAME}.service"

SRC_BIN_PATH="${PROJECT_DIR}/bin/${SERVICE_NAME}"
SRC_CONFIG_PATH="${PROJECT_DIR}/config/example.conf"
SRC_LIB_DIR="${PROJECT_DIR}/src"
SRC_UNIT_PATH="${PROJECT_DIR}/systemd/${UNIT_NAME}"

DEST_BIN_PATH="/usr/local/bin/${SERVICE_NAME}"
DEST_CONFIG_PATH="/etc/${SERVICE_NAME}.conf"
DEST_LIB_DIR="/usr/local/lib/${SERVICE_NAME}"
DEST_UNIT_PATH="/etc/systemd/system/${UNIT_NAME}"

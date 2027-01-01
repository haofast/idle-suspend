#!/usr/bin/env python3
import configparser
import sys
import os

from dataclasses import dataclass
from configparser import ConfigParser
from collections.abc import Callable
from pathlib import Path
from typing import Any


DEFAULT_CONFIG_PATH = Path("/etc/idle-suspend.conf")


def _resolve_config_path(config_path: Path | None = None) -> Path:
	if config_path is not None: return config_path
	env_path = os.environ.get("IDLE_SUSPEND_CONFIG")
	if env_path: return Path(env_path)
	return DEFAULT_CONFIG_PATH


@dataclass(frozen=True)
class ConfigField:
	ini_section: str
	ini_key: str
	env_key: str
	default_value: Any
	parse: Callable[[ConfigParser, ConfigField], Any]
	validate: Callable[[Any], str | None] | None = None


def _str_to_list(value: str):
	return [i.strip() for i in value.split(",")]


def _parse_str_list(parser: ConfigParser, cf: ConfigField) -> list[str]:
	if not parser.has_section(cf.ini_section): return _str_to_list(cf.default_value)
	return _str_to_list(parser.get(cf.ini_section, cf.ini_key, fallback=cf.default_value))


def _parse_int(parser: ConfigParser, cf: ConfigField) -> int:
	if not parser.has_section(cf.ini_section): return int(cf.default_value)
	return parser.getint(cf.ini_section, cf.ini_key, fallback=cf.default_value)


def _non_empty_str(value: str) -> str | None:
	return None if value else "must not be empty"


def _non_negative_int(value: int) -> str | None:
	return None if value >= 0 else "must be >= 0"


def _positive_int(value: int) -> str | None:
	return None if value > 0 else "must be > 0"


CONFIG_SCHEMA: tuple[ConfigField, ...] = (
	ConfigField(
		ini_section="monitor",
		ini_key="Interfaces",
		env_key="INTERFACES",
		default_value="",
		parse=_parse_str_list,
		validate=_non_empty_str,
	),
	ConfigField(
		ini_section="monitor",
		ini_key="TrafficThresholdBytes",
		env_key="TRAFFIC_THRESHOLD_BYTES",
		default_value=100 * 1024,
		parse=_parse_int,
		validate=_non_negative_int,
	),
	ConfigField(
		ini_section="monitor",
		ini_key="IdleTimeoutSeconds",
		env_key="IDLE_TIMEOUT_SECONDS",
		default_value=10 * 60,
		parse=_parse_int,
		validate=_positive_int,
	),
	ConfigField(
		ini_section="monitor",
		ini_key="CheckIntervalSeconds",
		env_key="CHECK_INTERVAL_SECONDS",
		default_value=10,
		parse=_parse_int,
		validate=_positive_int,
	),
)


def load_config(
	config_path: Path | None = None,
	config_schema: tuple[ConfigField, ...] = CONFIG_SCHEMA,
) -> dict[str, Any]:
	resolved_config_path = _resolve_config_path(config_path)

	try:
		parser = ConfigParser()
		values: dict[str, Any] = {}
		problems: list[str] = []

		if resolved_config_path.exists():
			parser.read(resolved_config_path, encoding="utf-8")

		for cf in config_schema:
			value = cf.parse(parser, cf)
			values[cf.env_key] = value

			if cf.validate is None: continue
			problem = cf.validate(value)

			if problem is None: continue
			problems.append(f"{cf.ini_key} {problem}")

	except (configparser.Error, ValueError) as exc:
		print(f"Error reading {resolved_config_path}: {exc}", file=sys.stderr)
		raise SystemExit(2) from exc

	if problems:
		for err in problems:
			print(f"Invalid configuration in {resolved_config_path}: {err}", file=sys.stderr)
		raise SystemExit(2)

	return values

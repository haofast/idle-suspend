import os
import sys
import configparser

from configparser import ConfigParser
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path


DEFAULT_CONFIG_PATH = Path("/etc/idle-suspend.conf")


def _resolve_config_path(config_path: Path | None = None) -> Path:
	if config_path: return config_path
	env_path = os.environ.get("IDLE_SUSPEND_CONFIG")
	if env_path: return Path(env_path)
	return DEFAULT_CONFIG_PATH


def _read_str_list(
	ctx: ConfigRuntimeCtx,
	ini_section: str,
	ini_key: str,
	default_value: list[str],
	predicate_fn: Callable[[list[str]], bool] | None = None,
	predicate_msg: str = "invalid string list value",
) -> list[str]:
	if not ctx.parser.has_section(ini_section): return default_value
	content = ctx.parser.get(ini_section, ini_key, fallback=",".join(default_value))
	values = [value.strip() for value in content.split(",")]

	if (predicate_fn and not predicate_fn(values)):
		ctx.problems.append(f"[{ini_section}] {ini_key} {predicate_msg}")
	return values


def _read_int(
	ctx: ConfigRuntimeCtx,
	ini_section: str,
	ini_key: str,
	default_value: int,
	predicate_fn: Callable[[int], bool] | None = None,
	predicate_msg: str = "invalid integer value",
) -> int:
	if not ctx.parser.has_section(ini_section): return default_value
	value = ctx.parser.getint(ini_section, ini_key, fallback=default_value)

	if predicate_fn and not predicate_fn(value):
		ctx.problems.append(f"[{ini_section}] {ini_key} {predicate_msg}")
	return value


@dataclass
class ConfigRuntimeCtx:
	parser: ConfigParser
	problems: list[str]


@dataclass(frozen=True)
class Config:
	monitor: MonitorConfig

	@classmethod
	def from_file(cls, config_path: Path | None = None):
		ctx = ConfigRuntimeCtx(parser=ConfigParser(), problems=[])
		resolved_config_path = _resolve_config_path(config_path)

		try:
			if resolved_config_path.exists():
				ctx.parser.read(resolved_config_path, encoding="utf-8")

			monitor = MonitorConfig.from_parser(ctx)

		except (configparser.Error, ValueError) as exc:
			print(f"Error reading {resolved_config_path}: {exc}", file=sys.stderr)
			raise SystemExit(2) from exc

		if ctx.problems:
			for err in ctx.problems: print(f"Invalid configuration: {err}", file=sys.stderr)
			raise SystemExit(2)

		return cls(monitor=monitor)


@dataclass(frozen=True)
class MonitorConfig:
	interfaces: list[str]
	traffic_threshold_bytes: int
	idle_timeout_seconds: int
	check_interval_seconds: int

	@classmethod
	def from_parser(cls, ctx: ConfigRuntimeCtx):
		return cls(
			interfaces=_read_str_list(
				ctx=ctx,
				ini_section="monitor",
				ini_key="Interfaces",
				default_value=[],
			),
			traffic_threshold_bytes=_read_int(
				ctx=ctx,
				ini_section="monitor",
				ini_key="TrafficThresholdBytes",
				default_value=102400,
			),
			idle_timeout_seconds=_read_int(
				ctx=ctx,
				ini_section="monitor",
				ini_key="IdleTimeoutSeconds",
				default_value=600,
			),
			check_interval_seconds=_read_int(
				ctx=ctx,
				ini_section="monitor",
				ini_key="CheckIntervalSeconds",
				default_value=10,
			),
		)

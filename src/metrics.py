#!/usr/bin/env python3
import subprocess


def get_active_users() -> set[str]:
	"""Returns a set of users that have active sessions."""
	try:
		result = subprocess.run(["who"], capture_output=True, text=True, check=True)
		lines = [line for line in result.stdout.splitlines() if line.split()]
		return { line.split()[0] for line in lines }

	except (OSError, subprocess.SubprocessError):
		return set()


def get_total_network_bytes(interfaces: list[str]) -> int:
	"""Returns the combined rx + tx network bytes across all specified interfaces"""
	bytes_per_interface = get_network_bytes(interfaces)
	return sum(bytes_per_interface.values())


def get_network_bytes(interfaces: list[str]) -> dict[str, int]:
	"""Returns the combined rx + tx network bytes per specified interface."""
	totals: dict[str, int] = { name: 0 for name in interfaces }
	if not totals: return totals

	try:
		with open('/proc/net/dev', 'r') as f:
			for line in f.readlines()[2:]:
				iface_part, separator, stats_part = line.partition(":")
				if not separator: continue

				iface = iface_part.strip()
				if not iface in totals.keys(): continue

				stats = stats_part.split()
				rx = int(stats[0]) # receive bytes
				tx = int(stats[8]) # transmit bytes
				totals[iface] = rx + tx

	except (OSError, ValueError, IndexError):
		return { name: 0 for name in interfaces }

	return totals

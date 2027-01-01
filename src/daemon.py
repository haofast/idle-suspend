#!/usr/bin/env python3
import time
import subprocess

from configuration import Config
from logger import log
from metrics import get_active_users, get_total_network_bytes


def main():
	config = Config.from_file()

	remaining_time = config.monitor.idle_timeout_seconds
	log(f"Idle-suspend daemon started. Timeout: {config.monitor.idle_timeout_seconds // 60} minutes.")

	last_bytes = get_total_network_bytes(config.monitor.interfaces)
	last_time = time.time()

	while True:
		time.sleep(config.monitor.check_interval_seconds)
		current_time = time.time()
		elapsed_interval = current_time - last_time

		current_bytes = get_total_network_bytes(config.monitor.interfaces)
		bytes_diff = current_bytes - last_bytes
		cps = bytes_diff / elapsed_interval if elapsed_interval > 0 else 0

		last_bytes = current_bytes
		last_time = current_time

		# 1. PAUSE CONDITION: Active user login
		if len(get_active_users()) > 0:
			if remaining_time != config.monitor.idle_timeout_seconds:
				log(f"Active user session detected. Pausing/Resetting countdown.")
			remaining_time = config.monitor.idle_timeout_seconds  # Reset timer so it starts fresh when they log out
			continue

		# 2. RESET CONDITION: Traffic exceeds threshold
		if cps > config.monitor.traffic_threshold_bytes:
			log(f"Traffic active ({int(cps / 1024)} KB/s). Resetting countdown timer.")
			remaining_time = config.monitor.idle_timeout_seconds
			continue

		# 3. COUNTDOWN CONDITION: System is idle
		remaining_time -= config.monitor.check_interval_seconds

		# Optional: Print milestone updates every 5 minutes to avoid flooding system logs
		if remaining_time % 300 == 0 or remaining_time <= 60:
			log(f"System idle. Time remaining until sleep: {remaining_time // 60}m {remaining_time % 60}s")

		# 4. SLEEP TRIGGER
		if remaining_time <= 0:
			log(f"Countdown reached 0. Initiating system suspend...")
			subprocess.run(['systemctl', 'suspend'])

			# Reset timer after the system wakes back up
			remaining_time = config.monitor.idle_timeout_seconds
			last_bytes = get_total_network_bytes(config.monitor.interfaces)
			last_time = time.time()


if __name__ == '__main__':
	main()

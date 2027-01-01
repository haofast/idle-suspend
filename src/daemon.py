#!/usr/bin/env python3
import time
import subprocess

from configuration import load_config
from logger import log
from metrics import get_active_users, get_total_network_bytes


def main():
	config = load_config()
	INTERFACES= config["INTERFACES"]
	TRAFFIC_THRESHOLD_BYTES = config["TRAFFIC_THRESHOLD_BYTES"]
	IDLE_TIMEOUT_SECONDS = config["IDLE_TIMEOUT_SECONDS"]
	CHECK_INTERVAL_SECONDS = config["CHECK_INTERVAL_SECONDS"]

	remaining_time = IDLE_TIMEOUT_SECONDS
	log(f"Idle-suspend daemon started. Timeout: {IDLE_TIMEOUT_SECONDS // 60} minutes.")

	last_bytes = get_total_network_bytes(INTERFACES)
	last_time = time.time()

	while True:
		time.sleep(CHECK_INTERVAL_SECONDS)
		current_time = time.time()
		elapsed_interval = current_time - last_time

		current_bytes = get_total_network_bytes(INTERFACES)
		bytes_diff = current_bytes - last_bytes
		cps = bytes_diff / elapsed_interval if elapsed_interval > 0 else 0

		last_bytes = current_bytes
		last_time = current_time

		# 1. PAUSE CONDITION: Active user login
		if len(get_active_users()) > 0:
			if remaining_time != IDLE_TIMEOUT_SECONDS:
				log(f"Active user session detected. Pausing/Resetting countdown.")
			remaining_time = IDLE_TIMEOUT_SECONDS  # Reset timer so it starts fresh when they log out
			continue

		# 2. RESET CONDITION: Traffic exceeds threshold
		if cps > TRAFFIC_THRESHOLD_BYTES:
			log(f"Traffic active ({int(cps / 1024)} KB/s). Resetting countdown timer.")
			remaining_time = IDLE_TIMEOUT_SECONDS
			continue

		# 3. COUNTDOWN CONDITION: System is idle
		remaining_time -= CHECK_INTERVAL_SECONDS

		# Optional: Print milestone updates every 5 minutes to avoid flooding system logs
		if remaining_time % 300 == 0 or remaining_time <= 60:
			log(f"System idle. Time remaining until sleep: {remaining_time // 60}m {remaining_time % 60}s")

		# 4. SLEEP TRIGGER
		if remaining_time <= 0:
			log(f"Countdown reached 0. Initiating system suspend...")
			subprocess.run(['systemctl', 'suspend'])

			# Reset timer after the system wakes back up
			remaining_time = IDLE_TIMEOUT_SECONDS
			last_bytes = get_total_network_bytes(INTERFACES)
			last_time = time.time()


if __name__ == '__main__':
	main()

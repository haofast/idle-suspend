#!/usr/bin/env python3
import time


def log(message: str):
	"""Prints a formatted and timestamped log message"""
	print(f"[{time.strftime('%Y-%m-%d %H:%M:%S' )}] {message}")

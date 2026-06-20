"""
Shared rate limiter instance used across the application.
"""
import os
from slowapi import Limiter
from slowapi.util import get_remote_address

# Ensure UTF-8 encoding on Windows to avoid GBK decode errors in starlette Config
os.environ.setdefault("PYTHONUTF8", "1")

limiter = Limiter(key_func=get_remote_address, default_limits=["120/minute"])

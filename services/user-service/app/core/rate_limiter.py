"""
Rate Limiting Configuration using slowapi.
"""

from slowapi import Limiter
from slowapi.util import get_remote_address

# Create limiter instance
limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])

# Rate limit strings for specific endpoints
RATE_LIMIT_LOGIN = "5/minute"  # 5 login attempts per minute per IP
RATE_LIMIT_REGISTER = "3/minute"  # 3 registration attempts per minute per IP
RATE_LIMIT_REFRESH = "10/minute"  # 10 token refreshes per minute per IP
RATE_LIMIT_GOOGLE_AUTH = "10/minute"  # 10 Google auth attempts per minute per IP

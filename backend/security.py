import hashlib
import hmac
import secrets
import time

from collections import defaultdict, deque
from threading import Lock

# Number of iterations used for password hashing.
ITERATIONS = 600_000

# Authentication sessions expire after eight hours.
SESSION_DURATION = 8 * 60 * 60

# Store recent login attempts in memory.
login_attempts = defaultdict(deque)

# Prevent simultaneous requests from interfering with each other.
attempt_lock = Lock()


def hash_password(password):
    """Securely hash a password using a random salt."""

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        ITERATIONS
    )

    return (
        f"{ITERATIONS}:"
        f"{salt.hex()}:"
        f"{password_hash.hex()}"
    )


def verify_password(password, stored_password):
    """Verify a password against its stored hash."""

    try:
        iterations, salt, original_hash = (
            stored_password.split(":")
        )

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            bytes.fromhex(salt),
            int(iterations)
        )

        # Use constant-time comparison for the hashes.
        return hmac.compare_digest(
            calculated_hash,
            bytes.fromhex(original_hash)
        )

    except (ValueError, TypeError):
        return False


def generate_token():
    """Generate a random authentication session token."""

    return secrets.token_urlsafe(32)


def hash_token(token):
    """Hash a session token before storing it."""

    return hashlib.sha256(
        token.encode()
    ).hexdigest()


def allow_login(ip_address, username):
    """Limit repeated authentication requests."""

    now = time.monotonic()

    keys = [
        f"ip:{ip_address}",
        f"user:{username}"
    ]

    with attempt_lock:

        # Remove login attempts older than 60 seconds.
        for key in list(login_attempts):

            attempts = login_attempts[key]

            while attempts and now - attempts[0] > 60:
                attempts.popleft()

            if not attempts:
                del login_attempts[key]

        # Allow up to 20 requests per IP address.
        if len(login_attempts[keys[0]]) >= 20:
            return False

        # Allow up to eight requests per username.
        if len(login_attempts[keys[1]]) >= 8:
            return False

        # Record the current login request.
        for key in keys:
            login_attempts[key].append(now)

        return True

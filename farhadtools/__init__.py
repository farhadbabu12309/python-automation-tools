"""farhadtools — the importable companion to Farhad's automation tools.

The standalone scripts in this repository (password-generator.py,
file-organizer.py, and the other automation tools) run on their own.
This small package collects the most useful bits so they can be
imported and reused from other Python programs:

    from farhadtools import generate_password
"""

import secrets
import string

__version__ = "0.1.0"

__all__ = ["generate_password", "__version__"]


def generate_password(length=16, *, symbols=True):
    """Generate a secure random password.

    Uses the :mod:`secrets` module, so the password is safe to use
    for real accounts. Letters and digits are always included;
    punctuation is included when ``symbols`` is True.

    Args:
        length: Number of characters (default 16, minimum 4).
        symbols: Include punctuation characters.

    Returns:
        A random password string of the requested length.
    """
    if length < 4:
        raise ValueError("length must be at least 4")
    alphabet = string.ascii_letters + string.digits
    if symbols:
        alphabet += string.punctuation
    return "".join(secrets.choice(alphabet) for _ in range(length))

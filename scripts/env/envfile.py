"""Shared helper for writing secret-bearing dotenv files."""

import os


def write_private(path, text):
    """Create owner-only with LF endings. Permissions are a no-op on Windows."""
    handle = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(handle, 'w', encoding='utf-8', newline='\n') as env_file:
        env_file.write(text)
    os.chmod(path, 0o600)

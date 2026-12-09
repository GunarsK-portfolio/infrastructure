"""Shared helper for writing secret-bearing dotenv files."""

import contextlib
import os
import tempfile


def write_private(path, text):
    """Replace path with owner-only LF text; a failed write keeps the old file. Permissions are a no-op on Windows."""
    path = os.fspath(path)
    handle, temp_path = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)),
                                         prefix=os.path.basename(path) + '.', suffix='.tmp')
    try:
        with os.fdopen(handle, 'w', encoding='utf-8', newline='\n') as env_file:
            env_file.write(text)
        os.replace(temp_path, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(temp_path)
        raise

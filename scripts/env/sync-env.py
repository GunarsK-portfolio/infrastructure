#!/usr/bin/env python3
"""Rebuild each consumer repo's .env from its .env.example, overwriting the shared keys with infrastructure/.env."""

import re
import sys
from pathlib import Path

from envfile import write_private

# Values infrastructure owns; a key reaches only a repo whose .env.example declares it
SHARED_KEYS = (
    'POSTGRES_SUPERUSER',
    'POSTGRES_SUPERUSER_PASSWORD',
    'POSTGRES_DB',
    'FLYWAY_USER',
    'FLYWAY_PASSWORD',
    'DB_USER',
    'DB_PASSWORD',
    'DB_USER_READONLY',
    'DB_PASSWORD_READONLY',
    'DB_USER_MESSAGING',
    'DB_PASSWORD_MESSAGING',
    'REDIS_PASSWORD',
    'S3_ACCESS_KEY',
    'S3_SECRET_KEY',
    'JWT_SECRET',
    'AWS_ACCESS_KEY_ID',
    'AWS_SECRET_ACCESS_KEY',
)

# Consumer key -> infrastructure key, where the repos named the same value differently
ALIASES = {
    'DB_NAME': 'POSTGRES_DB',
}

# Per-repo DB role: each repo calls its own role DB_USER in its .env
REPO_ALIASES = {
    'public-api': {'DB_USER': 'DB_USER_READONLY', 'DB_PASSWORD': 'DB_PASSWORD_READONLY'},
    'messaging-api': {'DB_USER': 'DB_USER_MESSAGING', 'DB_PASSWORD': 'DB_PASSWORD_MESSAGING'},
    'messaging-service': {'DB_USER': 'DB_USER_MESSAGING', 'DB_PASSWORD': 'DB_PASSWORD_MESSAGING'},
}

TARGETS = (
    'auth-service',
    'admin-api',
    'public-api',
    'files-api',
    'messaging-api',
    'messaging-service',
    'database',
)

KEY_LINE = re.compile(r'^([A-Z_][A-Z0-9_]*)=')


def read_env(path):
    """Parse KEY=value lines, ignoring comments and blanks."""
    values = {}
    for line in path.read_text(encoding='utf-8').splitlines():
        match = KEY_LINE.match(line)
        if match:
            values[match.group(1)] = line.split('=', 1)[1]
    return values


def resolve_base(repo_dir):
    """The committed example is always the base, so a retired key cannot linger."""
    example = repo_dir / '.env.example'
    return example if example.exists() else None


def alias_map(repo_dir):
    """Global aliases plus per-repo identity overrides."""
    return {**ALIASES, **REPO_ALIASES.get(repo_dir.name, {})}


def sync(repo_dir, base, source):
    """Rewrite repo_dir/.env from base, overwriting every shared value."""
    aliases = alias_map(repo_dir)
    synced = []
    lines = []
    for line in base.read_text(encoding='utf-8').splitlines():
        match = KEY_LINE.match(line)
        key = match.group(1) if match else None
        source_key = aliases.get(key, key)
        if source_key in SHARED_KEYS and source_key in source:
            lines.append(f'{key}={source[source_key]}')
            synced.append(key)
        else:
            lines.append(line)

    write_private(repo_dir / '.env', '\n'.join(lines) + '\n')
    return synced


def main():
    root = Path(__file__).resolve().parents[3]
    infra_env = root / 'infrastructure' / '.env'
    if not infra_env.exists():
        print(f"Error: {infra_env} not found.")
        print("Run 'task secrets:generate' in infrastructure first.")
        sys.exit(1)

    source = read_env(infra_env)

    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    targets = [Path(a).resolve() for a in args] if args else [root / n for n in TARGETS]

    # The directory name picks the DB role, so an unknown name could receive another repo's credentials
    unknown = [repo_dir for repo_dir in targets if repo_dir.name not in TARGETS]
    if unknown:
        for repo_dir in unknown:
            print(f"Error: {repo_dir} is not one of {', '.join(TARGETS)}")
        sys.exit(1)

    # Resolve every target up front so a bad path cannot leave repos half-synced
    bases = [(repo_dir, resolve_base(repo_dir)) for repo_dir in targets]
    unresolved = [repo_dir for repo_dir, base in bases if base is None]
    if unresolved:
        for repo_dir in unresolved:
            print(f"Error: {repo_dir} has no .env.example")
        sys.exit(1)

    # Only keys a target declares are required, so a value one repo needs cannot block the others
    missing = set()
    for repo_dir, base in bases:
        aliases = alias_map(repo_dir)
        for key in read_env(base):
            source_key = aliases.get(key, key)
            if source_key in SHARED_KEYS and source_key not in source:
                missing.add(source_key)
    if missing:
        print(f"Error: infrastructure/.env is missing: {', '.join(sorted(missing))}")
        sys.exit(1)

    for repo_dir, base in bases:
        synced = sync(repo_dir, base, source)
        print(f"[SUCCESS] {repo_dir.name} - rebuilt, {len(synced)} shared keys synced")


if __name__ == '__main__':
    main()

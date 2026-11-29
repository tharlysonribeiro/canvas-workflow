#!/usr/bin/env python3
"""Resolve Canvas package defaults and optional personal TOML configuration."""
import argparse
import json
from pathlib import Path
import tomllib

PACKAGE_ROOT = Path(__file__).resolve().parents[3]
PERSONAL_CONFIG = Path.home() / '.config' / 'canvas' / 'config.toml'


def merge(defaults, overrides):
    result = dict(defaults)
    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = value
    return result


def resolve(default_path, personal_path, host):
    with default_path.open('rb') as file:
        defaults = tomllib.load(file)
    if personal_path.exists():
        with personal_path.open('rb') as file:
            defaults = merge(defaults, tomllib.load(file))
    models = defaults.get('models', {})
    if not isinstance(models, dict) or not isinstance(models.get(host, {}), dict):
        raise ValueError(f'models.{host} must be a TOML table')
    return {**{key: value for key, value in defaults.items() if key != 'models'},
            'models': models.get(host, {})}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', choices=('codex', 'claude'), required=True)
    args = parser.parse_args()
    try:
        result = resolve(PACKAGE_ROOT / 'config' / 'defaults.toml', PERSONAL_CONFIG, args.host)
    except (OSError, ValueError, tomllib.TOMLDecodeError) as error:
        parser.exit(1, f'Cannot read Canvas configuration: {error}\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

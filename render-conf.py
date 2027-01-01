#!/usr/bin/env python3
"""Render taiga-front conf.json from conf.json.template and environment variables."""

import json
import os
import re
import sys

VAR_PATTERN = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


def expand_value(value):
    if isinstance(value, str):
        return VAR_PATTERN.sub(lambda m: os.environ.get(m.group(1), ""), value)
    if isinstance(value, list):
        return [expand_value(item) for item in value]
    if isinstance(value, dict):
        return {k: expand_value(v) for k, v in value.items()}
    return value


def main():
    if len(sys.argv) < 3:
        sys.exit("Usage: render-conf.py <template_path> <output_path> [<output_path> ...]")

    template_path = sys.argv[1]
    output_paths = sys.argv[2:]

    with open(template_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    data = expand_value(data)

    google_auth = data.setdefault("googleAuth", {})

    raw_enabled = os.environ.get("GOOGLE_AUTH_ENABLED")
    if raw_enabled is not None and raw_enabled.strip() != "":
        google_auth["enabled"] = raw_enabled.strip().lower() in ("1", "true", "yes", "on")
    else:
        google_auth["enabled"] = bool(google_auth.get("clientId"))

    raw_domains = os.environ.get("GOOGLE_AUTH_ALLOWED_DOMAINS")
    if raw_domains is not None:
        google_auth["allowedDomains"] = [
            domain.strip() for domain in raw_domains.split(",") if domain.strip()
        ]

    rendered = json.dumps(data, indent=4) + "\n"
    for out_path in output_paths:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(rendered)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Run a BigQuery SQL query using the Cloud Agent service account secret.

Cloud Agents inject GOOGLE_APPLICATION_CREDENTIALS as inline JSON, not a file
path. The BigQuery HTTP MCP server also fails OAuth on cloud (DCR bug). This
script is the reliable fallback for agents in this environment.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile


def _ensure_credentials_file() -> None:
    raw = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", "")
    if not raw:
        sys.exit("GOOGLE_APPLICATION_CREDENTIALS is not set.")
    if raw.startswith("{") and not os.path.isfile(raw):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as handle:
            handle.write(raw)
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = handle.name


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a BigQuery read-only query.")
    parser.add_argument("sql", help="SQL query (SELECT recommended)")
    parser.add_argument(
        "--max-rows",
        type=int,
        default=100,
        help="Maximum rows to print (default: 100)",
    )
    args = parser.parse_args()

    _ensure_credentials_file()

    from google.cloud import bigquery

    client = bigquery.Client()
    rows = client.query(args.sql).result(max_results=args.max_rows)
    output = [dict(row.items()) for row in rows]
    print(json.dumps(output, indent=2, default=str))


if __name__ == "__main__":
    main()

#!/usr/bin/env bash
# Rebuild everything from the public FFIEC file. Requires: pip install -r requirements.txt
set -euo pipefail
cd "$(dirname "$0")"
python scripts/fetch_ffiec.py 09/30/2026
cd dbt_project
export DBT_SEND_ANONYMOUS_USAGE_STATS=false
dbt run --profiles-dir .
dbt docs generate --profiles-dir .      # catalog.json: column types for the lineage parser
# models + tests, emitting OpenLineage events (with column lineage) to a local file
rm -f ../lineage/openlineage_dbt_events.ndjson
OPENLINEAGE__TRANSPORT__TYPE=file OPENLINEAGE__TRANSPORT__LOG_FILE_PATH=../lineage/openlineage_dbt_events.ndjson \
OPENLINEAGE__TRANSPORT__APPEND=true dbt-ol build --profiles-dir .
cd ..
python scripts/build_lineage.py

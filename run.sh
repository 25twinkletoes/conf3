#!/usr/bin/env bash
set -e
PYTHONPATH=src python3 -m config_parser.cli "$@"

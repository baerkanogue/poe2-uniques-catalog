#!/usr/bin/env bash

if [ ! -t 0 ]; then
    konsole -e "$0" "$@"
    exit
fi

set -e
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if ! command -v python3 >/dev/null 2>&1; then
    echo "Python not detected. Please install Python."
    exit 1
fi

exec "$VENV_PATH/bin/python" catalog.py
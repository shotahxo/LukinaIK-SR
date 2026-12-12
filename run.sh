#!/bin/sh
# Запуск транслятора: ./run.sh -i FILE
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) || exit 1
python=${PYTHON:-"$root/.venv/bin/python"}
if [ -z "${PYTHON:-}" ] && [ ! -x "$python" ]; then
    python=python3
fi
PYTHONPATH="$root/src${PYTHONPATH:+:$PYTHONPATH}" exec "$python" -m configxml "$@"

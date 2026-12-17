#!/bin/sh
# Auditoría de dependencias Python y Node.
# Uso: sh scripts/audit.sh
# Requiere pip-audit en el entorno virtual (requirements-dev.txt) y Node/npm.
set -u

RAIZ="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$RAIZ"

if [ -x ".venv/Scripts/python.exe" ]; then
    PYTHON=".venv/Scripts/python.exe"
elif [ -x ".venv/bin/python" ]; then
    PYTHON=".venv/bin/python"
else
    PYTHON="python"
fi

ESTADO=0

echo "== Auditoría de dependencias Python (pip-audit) =="
"$PYTHON" -m pip_audit -r requirements.txt || ESTADO=1

echo "== Auditoría de dependencias Node (npm audit) =="
npm --prefix frontend audit || ESTADO=1

if [ "$ESTADO" -ne 0 ]; then
    echo "Auditoría finalizada con hallazgos."
else
    echo "Auditoría completada sin hallazgos."
fi

exit "$ESTADO"

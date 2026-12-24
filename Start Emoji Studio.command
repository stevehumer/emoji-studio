#!/bin/bash
cd "$(dirname "$0")" || exit 1
py=/usr/bin/python3
if [ -x .venv/bin/python ]; then py=.venv/bin/python; fi
if ! "$py" -c 'import PIL,numpy' >/dev/null 2>&1; then
 echo 'Install the two local dependencies using the README instructions, then reopen this file.'
 read -r -p 'Press Return to close.'
 exit 1
fi
exec "$py" -B studio.py serve

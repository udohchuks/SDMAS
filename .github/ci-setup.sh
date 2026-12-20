#!/bin/sh
# SDMAS needs the pinned RoboTalk checkout beside the repo (see native.py, D004).
set -e
REV=$(python -c "import re; print(re.search(r'REV = \"([0-9a-f]+)\"', open('native.py').read()).group(1))")
git clone -q https://github.com/DorianAtSchool/robotalk.git ../robotalk
git -C ../robotalk checkout -q "$REV"
echo "RoboTalk at $REV"

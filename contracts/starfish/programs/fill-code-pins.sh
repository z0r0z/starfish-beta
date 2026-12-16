#!/bin/bash
# Writes the code hashes of the current compile into programs/pins.json (`code`), as printed by the deploy script's `codePins()`.
# It edits pins.json in place: for seeing the suite pass before the final pins are published, run it in a copy of the package.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp); trap 'rm -f "$out"' EXIT
forge script script/DeployTacitBlocksV2.s.sol --sig 'codePins()' > "$out" 2>&1 || { cat "$out" >&2; exit 1; }
python3 -I - "$out" <<'PY'
import re, sys
h = re.findall(r'^\s*(0x[0-9a-f]{64})\s*$', open(sys.argv[1]).read(), re.M)
names = 'TacitBlocksV2 TacitV2Boxes TacitV2Box TacitV2Zap ZirenBlockVerifier SP1BlockVerifier SP1VerifierPraxis FixedTurns TacitSeatsV2 TacitV2Calls TacitV2Lens ZirenStreamGate'.split()
if len(h) < len(names):
    sys.exit('unexpected codePins() output')
p = 'programs/pins.json'
s = open(p).read()
for n, v in zip(names, h):
    s, k = re.subn('("%s": ")0x[0-9a-f]{64}' % n, r'\g<1>' + v, s, count=1)
    if k != 1:
        sys.exit('no pin named ' + n)
    print(n, v)
open(p, 'w').write(s)
PY

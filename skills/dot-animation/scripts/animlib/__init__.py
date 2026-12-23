"""Animation sheets on top of the dot-costume skill (3D cloth, original body dots)."""
import os
import sys

SKILL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
COSTUME = os.path.join(os.path.dirname(SKILL), 'dot-costume', 'scripts')
if not os.path.isdir(os.path.join(COSTUME, 'costumelib')):
    sys.exit(f"error: this skill dresses its figures with the dot-costume skill, which should stand next to it: {COSTUME}")
sys.path.insert(0, COSTUME)

import costumelib          # noqa: E402,F401  (it also makes the renderer's dotlib importable)

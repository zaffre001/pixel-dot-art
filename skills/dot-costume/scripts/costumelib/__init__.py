"""Costume planning on top of the pixel-dot-art renderer."""
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
SKILL = os.path.dirname(os.path.dirname(HERE))
RENDERER = os.path.join(os.path.dirname(SKILL), 'pixel-dot-art', 'scripts')
if not os.path.isdir(os.path.join(RENDERER, 'dotlib')):
    sys.exit(f"error: this skill draws with the pixel-dot-art skill, which should stand next to it: {RENDERER}")
sys.path.insert(0, RENDERER)

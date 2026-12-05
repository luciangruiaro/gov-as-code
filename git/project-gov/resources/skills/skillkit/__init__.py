"""The skills installer's library: trusted sources, git and file helpers, copy and submodule modes, updates, review.

The command line is ../skills.py. Standard library only, plus the git command line.
"""
from __future__ import annotations


class SkillsError(Exception):
    """A failure the user should read: its message is printed as is, and the command exits 1."""

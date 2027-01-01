"""Launch the native Blood executable bundled with this distribution."""

import os
from pathlib import Path
import subprocess
import sys

__version__ = "0.3.0.dev1"


def main():
    name = "zwi.exe" if os.name == "nt" else "zwi"
    binary = str(Path(__file__).resolve().parent / "_native" / name)
    args = [binary, *sys.argv[1:]]
    if os.name == "nt":
        return subprocess.call(args)
    os.execv(binary, args)

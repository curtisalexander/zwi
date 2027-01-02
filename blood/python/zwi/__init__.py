"""Launch the native Blood executable bundled with this distribution."""

import os
from pathlib import Path
import subprocess
import sys
import sysconfig

__version__ = "0.3.0.dev2"


def main():
    name = "zwi.exe" if os.name == "nt" else "zwi"
    # Wheel installers place .data/scripts here, independent of PATH or cwd.
    binary = str(Path(sysconfig.get_path("scripts")) / name)
    args = [binary, *sys.argv[1:]]
    if os.name == "nt":
        return subprocess.call(args)
    os.execv(binary, args)

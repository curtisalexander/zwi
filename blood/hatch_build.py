"""Bundle an already-built native executable, without invoking a compiler."""

import os
from pathlib import Path
import sys
import sysconfig

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class CustomBuildHook(BuildHookInterface):
    def initialize(self, version, build_data):
        source = os.environ.get("ZWI_BLOOD_BINARY")
        if not source:
            raise ValueError(
                "Build with BLOOD_CPU=generic blood build -o <binary> from blood/, "
                "then set ZWI_BLOOD_BINARY to that executable before uv build --wheel."
            )
        binary = Path(source).resolve(strict=True)
        if not binary.is_file():
            raise ValueError(f"Not a native executable: {binary}")
        if os.name != "nt" and not os.access(binary, os.X_OK):
            raise ValueError(f"Native executable lacks execute permission: {binary}")

        platform = sysconfig.get_platform().replace("-", "_").replace(".", "_")
        if sys.platform == "darwin":
            if os.uname().machine != "arm64":
                raise ValueError("The experimental Blood macOS wheel requires arm64")
            # Blood 0.0.30 requires macOS 15, even if Python targets an older OS.
            platform = "macosx_15_0_arm64"
        name = "zwi.exe" if os.name == "nt" else "zwi"
        build_data["pure_python"] = False
        build_data["tag"] = f"py3-none-{platform}"
        build_data["force_include"][str(binary)] = f"zwi/_native/{name}"

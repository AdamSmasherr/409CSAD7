"""Configure, build, test and verify hello on Windows, Linux and macOS."""
from pathlib import Path
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    print("+ " + " ".join(map(str, args)), flush=True)
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    try:
        cmake = shutil.which("cmake")
        if not cmake:
            raise RuntimeError("CMake is not in PATH; add the installed CMake bin directory")
        ctest = str(Path(cmake).with_name("ctest.exe" if os.name == "nt" else "ctest"))
        run(cmake, "-S", ".", "-B", "build", "-DCMAKE_BUILD_TYPE=Release")
        run(cmake, "--build", "build", "--config", "Release", "--parallel", "2")
        run(ctest, "--test-dir", "build", "-C", "Release", "--output-on-failure",
            "--output-junit", "test-results.xml")
        name = "hello.exe" if os.name == "nt" else "hello"
        candidates = [ROOT / "build" / "Release" / name, ROOT / "build" / name]
        executable = next((p for p in candidates if p.is_file()), None)
        if executable is None:
            raise RuntimeError("hello executable was not produced")
        result = subprocess.run([str(executable)], cwd=ROOT, check=True, text=True, capture_output=True)
        if result.stdout != "Hello World!\n":
            raise RuntimeError(f"Unexpected hello stdout: {result.stdout!r}")
        print(f"EXECUTABLE: {executable.relative_to(ROOT)}", flush=True)
        print(result.stdout, end="", flush=True)
        print("CI PASSED", flush=True)
        return 0
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"CI FAILED: {error}", file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

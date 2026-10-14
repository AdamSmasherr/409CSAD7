"""Deterministic tools used by the build-engineer Copilot agent."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
STAGES = {
    "create-project": "project-scaffold",
    "create-build": "build-and-test",
    "create-actions": "github-actions",
}
IGNORE = ["/build/", "/validation/", "/tmp/", "/output/", "/recordings/",
          "__pycache__/", "*.pyc", ".env", ".env.*", "*.pem", "*.key", ".vs/", ".vscode/"]


def run(*args):
    print("+ " + " ".join(map(str, args)), flush=True)
    return subprocess.run(args, cwd=ROOT, check=True, text=True, capture_output=False)


def safe_path(relative):
    path = ROOT / relative
    if path.is_symlink() or any(p.is_symlink() for p in path.parents if p != ROOT.parent):
        raise RuntimeError(f"Symbolic link is not allowed: {relative}")
    if not path.resolve().is_relative_to(ROOT):
        raise RuntimeError(f"Path escapes repository: {relative}")
    return path


def git_init():
    git_dir = ROOT / ".git"
    if not git_dir.exists():
        run("git", "init", "-b", "develop")
    top = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], cwd=ROOT, encoding="utf-8").strip()
    if Path(top).resolve() != ROOT:
        raise RuntimeError("Run in a dedicated repository, not a nested directory")
    path = safe_path(".gitignore")
    content = path.read_text(encoding="utf-8") if path.exists() else ""
    missing = [pattern for pattern in IGNORE if pattern not in content.splitlines()]
    if missing:
        path.write_text(content.rstrip() + "\n" + "\n".join(missing) + "\n", encoding="utf-8")
    run("git", "status", "--short")


def generate(command):
    assets = ROOT / ".github" / "skills" / STAGES[command] / "assets"
    files = sorted(p for p in assets.rglob("*") if p.is_file())
    if not files:
        raise RuntimeError(f"Missing skill assets: {assets}")
    planned = []
    for source in files:
        safe_path(source.relative_to(ROOT))
        relative = source.relative_to(assets)
        target = safe_path(relative)
        if target.exists():
            if not target.is_file() or target.read_bytes() != source.read_bytes():
                raise RuntimeError(f"Conflict; preserving existing file: {relative}")
        else:
            planned.append((source, target))
    for source, target in planned:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as output:
            output.write(source.read_bytes())
        print(f"Created {target.relative_to(ROOT)}", flush=True)
    print(f"{command}: {len(planned)} created, {len(files) - len(planned)} unchanged", flush=True)


def check():
    required = ["README.md", ".gitignore", "docs/architecture.md", "docs/usage.md",
                ".github/agents/build-engineer.agent.md", "src/main.cpp", "src/add.cpp",
                "include/add.hpp", "CMakeLists.txt", "tests/test_add.cpp",
                "tests/check_hello.cmake", "scripts/ci.py", "docs/project.md"]
    required += [f".github/skills/{skill}/SKILL.md" for skill in STAGES.values()]
    required += [f".github/prompts/{command}.prompt.md" for command in ["git-init", *STAGES, "check", "init"]]
    for relative in required:
        if not safe_path(relative).is_file():
            raise RuntimeError(f"Missing required file: {relative}")
    workflow = json.loads(safe_path(".github/workflows/ci.yml").read_text(encoding="utf-8"))
    triggers = workflow["on"]
    if not {"push", "pull_request", "workflow_dispatch"} <= triggers.keys():
        raise RuntimeError("Missing CI trigger")
    for event in ["push", "pull_request"]:
        if not {"develop", "master"} <= set(triggers[event]["branches"]):
            raise RuntimeError(f"Missing develop/master trigger: {event}")
    if len(workflow["jobs"]) != 1:
        raise RuntimeError("CI must contain exactly one matrix job")
    job = workflow["jobs"]["build-test"]
    if set(job["strategy"]["matrix"]["os"]) != {"ubuntu-latest", "windows-latest", "macos-latest"}:
        raise RuntimeError("CI must cover all three operating systems")
    steps = job["steps"]
    if [s["run"] for s in steps if "run" in s] != ["python scripts/ci.py"]:
        raise RuntimeError("Workflow must delegate build/test to scripts/ci.py")
    for action in ["actions/checkout@", "actions/setup-python@", "actions/upload-artifact@"]:
        if not any(s.get("uses", "").startswith(action) for s in steps):
            raise RuntimeError(f"Missing action: {action}")
    tracked = subprocess.check_output(["git", "ls-files"], cwd=ROOT, encoding="utf-8").splitlines()
    forbidden = [p for p in tracked if p.startswith(("build/", "validation/", "recordings/"))
                 or Path(p).name.startswith(".env") or Path(p).suffix in {".pem", ".key"}]
    if forbidden:
        raise RuntimeError(f"Generated files or secrets tracked: {forbidden}")
    run("git", "check-ignore", "build/CMakeCache.txt", ".env", "validation/log.txt")
    run(sys.executable, str(ROOT / "scripts" / "ci.py"))
    print("CHECK PASSED: structure, workflow, Git ignore, build and tests", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["git-init", *STAGES, "check", "init"])
    command = parser.parse_args().command
    try:
        commands = ["git-init", *STAGES, "check"] if command == "init" else [command]
        for stage in commands:
            print(f"=== {stage} ===", flush=True)
            if stage == "git-init":
                git_init()
            elif stage == "check":
                check()
            else:
                generate(stage)
        print(f"SUCCESS: {command}", flush=True)
        return 0
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"ERROR in {stage}: {error}", file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

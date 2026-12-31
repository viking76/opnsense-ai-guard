import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_check(name, command):
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    return {
        "name": name,
        "passed": result.returncode == 0,
        "return_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


def main():
    checks = [
        run_check("rust-tests", ["cargo", "test", "--manifest-path", "build/Cargo.toml"]),
        run_check("python-ai-tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests/ai"]),
        run_check("python-ids-tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests/ids"]),
        run_check("python-iso-tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests/iso"]),
        run_check(
            "manifest-verify",
            [
                "cargo",
                "run",
                "--quiet",
                "--manifest-path",
                "build/Cargo.toml",
                "--",
                "verify",
                "--manifest",
                "build/manifest.env",
            ],
        ),
        run_check(
            "build-dry-run",
            [
                "cargo",
                "run",
                "--quiet",
                "--manifest-path",
                "build/Cargo.toml",
                "--",
                "build",
                "--dry-run",
                "--manifest",
                "build/manifest.env",
            ],
        ),
    ]
    hardware = [
        {
            "name": "iso-appliance-validation",
            "status": "blocked",
            "reason": "Requires FreeBSD 15.1 and OPNsense 26.7.11",
        },
        {
            "name": "suricata-appliance-validation",
            "status": "blocked",
            "reason": "Requires FreeBSD 15.1 and OPNsense 26.7.11",
        },
        {
            "name": "reference-resource-measurement",
            "status": "blocked",
            "reason": "Requires the reference appliance",
        },
    ]
    print(json.dumps({"checks": checks, "hardware": hardware}, indent=2))
    return 0 if all(check["passed"] for check in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())

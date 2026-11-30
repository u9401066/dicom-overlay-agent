"""Regression tests for the OpenClaw install path.

Both failures were reproduced on a clean Windows checkout on 2026-11-30: npm 6
stopped with an unrelated-looking error, and one transient file lock during
pruning made every later install fail.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[2]
_STAGE_SCRIPT = _REPO_ROOT / "scripts" / "stage-codex-auth-migration-provider.ps1"
_TOOLCHAIN_CHECK = _REPO_ROOT / "scripts" / "check-node-toolchain.cjs"
_LOCKFILE = _REPO_ROOT / "openclaw" / "package-lock.json"
_DEPENDENCIES = ("typebox", "ws", "zod")

windows_only = pytest.mark.skipif(
    sys.platform != "win32", reason="Windows PowerShell staging script"
)


def _write(path: Path, text: str = "x") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _provider_source(repo: Path) -> Path:
    return repo / "openclaw" / "node_modules" / "@openclaw" / "codex"


def _provider_destination(repo: Path) -> Path:
    runtime = repo / "openclaw" / "node_modules" / "openclaw"
    return runtime / "dist" / "extensions" / "codex"


def _make_source(repo: Path) -> Path:
    source = _provider_source(repo)
    _write(
        source / "package.json",
        json.dumps({"name": "@openclaw/codex", "version": "2026.7.1-1"}),
    )
    _write(source / "openclaw.plugin.json", "{}")
    _write(source / "dist" / "index.js", "export default 'pinned';")
    for dependency in _DEPENDENCIES:
        _write(source / "node_modules" / dependency / "package.json", "{}")
    return source


@pytest.fixture
def fake_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / "openclaw" / "node_modules" / "openclaw" / "dist").mkdir(parents=True)
    _make_source(repo)
    return repo


def _stage(repo: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(_STAGE_SCRIPT),
            "-RepoRoot",
            str(repo),
        ],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=90,
    )


def _snapshot(root: Path) -> dict[str, bytes]:
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


@windows_only
def test_stage_resumes_an_interrupted_prune_without_touching_the_staged_copy(
    fake_repo: Path,
) -> None:
    first = _stage(fake_repo)
    assert first.returncode == 0, first.stdout + first.stderr
    destination = _provider_destination(fake_repo)
    staged = _snapshot(destination)

    # The observed state: dist/ was already deleted, the dependencies were not.
    source = _make_source(fake_repo)
    shutil.rmtree(source / "dist")

    resumed = _stage(fake_repo)

    assert resumed.returncode == 0, resumed.stdout + resumed.stderr
    assert "Resuming an interrupted Codex runtime prune" in resumed.stdout
    assert not source.exists()
    assert _snapshot(destination) == staged


@windows_only
def test_stage_rejects_an_incomplete_source_without_a_staged_copy(
    fake_repo: Path,
) -> None:
    shutil.rmtree(_provider_source(fake_repo) / "dist")

    result = _stage(fake_repo)

    assert result.returncode != 0
    assert "dist/index.js is missing" in result.stdout + result.stderr


@windows_only
@pytest.mark.parametrize(
    "damage",
    ["missing_entry", "missing_dependency", "wrong_version"],
)
def test_stage_does_not_resume_from_an_untrusted_staged_copy(
    fake_repo: Path, damage: str
) -> None:
    assert _stage(fake_repo).returncode == 0
    destination = _provider_destination(fake_repo)
    if damage == "missing_entry":
        (destination / "dist" / "index.js").unlink()
    elif damage == "missing_dependency":
        shutil.rmtree(destination / "node_modules" / "zod")
    else:
        _write(
            destination / "package.json",
            json.dumps({"name": "@openclaw/codex", "version": "0.0.0"}),
        )
    shutil.rmtree(_make_source(fake_repo) / "dist")

    result = _stage(fake_repo)

    assert result.returncode != 0
    assert "Resuming" not in result.stdout


@windows_only
def test_stage_retries_a_transient_file_lock(fake_repo: Path) -> None:
    locked = _provider_source(fake_repo) / "node_modules" / "typebox" / "package.json"
    staged_marker = _provider_destination(fake_repo) / "migration-bundle.json"
    handle = locked.open("rb")  # Windows denies deletion while this is open.

    def release_after_pruning_starts() -> None:
        deadline = time.monotonic() + 60
        while not staged_marker.exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        time.sleep(1.0)
        handle.close()

    releaser = threading.Thread(target=release_after_pruning_starts)
    releaser.start()
    try:
        result = _stage(fake_repo)
    finally:
        releaser.join()
        handle.close()

    assert result.returncode == 0, result.stdout + result.stderr
    assert not _provider_source(fake_repo).exists()


@windows_only
def test_stage_recovers_after_a_persistent_lock_is_released(fake_repo: Path) -> None:
    source = _provider_source(fake_repo)
    locked = source / "node_modules" / "typebox" / "package.json"
    with locked.open("rb"):
        blocked = _stage(fake_repo)
    assert blocked.returncode != 0
    assert source.exists()
    assert not (source / "dist" / "index.js").exists()

    recovered = _stage(fake_repo)

    assert recovered.returncode == 0, recovered.stdout + recovered.stderr
    assert not source.exists()


def _node() -> str:
    bundled = _REPO_ROOT / "node" / ("node.exe" if sys.platform == "win32" else "node")
    node = str(bundled) if bundled.exists() else shutil.which("node")
    if node is None:
        pytest.skip("Node.js is not available")
    return node


def _problems(node_version: str, npm_version: str, engine_range: str) -> list[str]:
    arguments = ", ".join(
        json.dumps(value) for value in (node_version, npm_version, engine_range)
    )
    script = (
        f"const check = require({json.dumps(str(_TOOLCHAIN_CHECK))});"
        f"console.log(JSON.stringify(check.findProblems({arguments})));"
    )
    result = subprocess.run(
        [_node(), "-e", script], check=True, capture_output=True, text=True, timeout=30
    )
    problems: list[str] = json.loads(result.stdout)
    return problems


def _pinned_engine_range() -> str:
    lock = json.loads(_LOCKFILE.read_text(encoding="utf-8"))
    return str(lock["packages"]["node_modules/openclaw"]["engines"]["node"])


@pytest.mark.parametrize(
    ("node_version", "supported"),
    [
        ("v14.17.0", False),
        ("v22.22.2", False),
        ("v22.22.3", True),
        ("v23.0.0", False),
        ("v24.14.9", False),
        ("v24.15.0", True),
        ("v25.8.9", False),
        ("v25.9.0", True),
        ("v26.0.0", True),
    ],
)
def test_toolchain_check_applies_every_engine_range_boundary(
    node_version: str, supported: bool
) -> None:
    engine_range = ">=22.22.3 <23 || >=24.15.0 <25 || >=25.9.0"
    problems = _problems(node_version, "11.0.0", engine_range)
    assert (problems == []) is supported


def test_toolchain_check_reports_npm_that_cannot_read_the_lockfile() -> None:
    problems = _problems("v24.18.0", "6.14.13", ">=24.15.0")
    assert len(problems) == 1
    assert "lockfile v3" in problems[0]
    assert _problems("v24.18.0", "7.0.0", ">=24.15.0") == []


def test_toolchain_check_cli_uses_the_lockfile_and_the_selected_npm(
    tmp_path: Path,
) -> None:
    old_npm = tmp_path / "npm-cli.js"
    old_npm.write_text("console.log('6.14.13');", encoding="utf-8")

    result = subprocess.run(
        [_node(), str(_TOOLCHAIN_CHECK), str(_LOCKFILE), str(old_npm)],
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 1
    assert "npm 6.14.13 cannot read" in result.stderr
    assert "Install Node.js 24 LTS" in result.stderr


def test_toolchain_check_understands_the_pinned_engine_range() -> None:
    assert "unsupported" in _problems("v14.17.0", "11.0.0", _pinned_engine_range())[0]


def test_toolchain_check_rejects_an_unknown_range_format() -> None:
    with pytest.raises(subprocess.CalledProcessError):
        _problems("v24.18.0", "11.0.0", "^24.15.0")


def test_runtime_staging_never_copies_source_maps() -> None:
    # Source maps have the longest names. Copying them broke the 260-character
    # path limit in an ordinary checkout, and the CI runner cannot show that.
    script = (_REPO_ROOT / "scripts" / "stage-openclaw-runtime.ps1").read_text(
        encoding="utf-8"
    )
    assert "robocopy.exe $sourcePath $dest /E /XF *.map" in script
    assert "if ($LASTEXITCODE -ge 8)" in script
    assert "Copy-Item -LiteralPath $source -Destination $dest -Recurse" not in script


def test_installer_checks_the_toolchain_before_running_npm() -> None:
    installer = (_REPO_ROOT / "scripts" / "install-openclaw-local.bat").read_text(
        encoding="utf-8"
    )
    assert installer.index("call :check_node_toolchain") < installer.index(
        "call :run_npm ci"
    )
    assert (
        r'"node\node.exe" scripts\check-node-toolchain.cjs '
        r'"openclaw\package-lock.json" "!NPM_CLI_JS!"'
    ) in installer

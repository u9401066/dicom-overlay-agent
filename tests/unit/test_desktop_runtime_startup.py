from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from dicom_overlay.__main__ import _requested_modality, _start_desktop_runtime
from dicom_overlay.domain.entities import Modality


class _Gateway:
    def __init__(
        self,
        *,
        ready: bool = True,
        missing: bool = False,
        events: list[str] | None = None,
    ) -> None:
        self.ready = ready
        self.missing = missing
        self.started = False
        self.events = events

    def start(self) -> None:
        if self.missing:
            raise FileNotFoundError("node missing")
        self.started = True
        if self.events is not None:
            self.events.append("gateway_start")

    async def wait_ready(self) -> bool:
        if self.events is not None:
            self.events.append("gateway_wait")
        return self.ready


class _Agent:
    def __init__(self, events: list[str] | None = None) -> None:
        self._gateway = None
        self.started = False
        self.events = events

    async def start(self) -> None:
        self.started = True
        if self.events is not None:
            self.events.append("agent_start")


class _Mcp:
    def __init__(self) -> None:
        self.started = False

    async def start(self) -> None:
        self.started = True


def test_desktop_runtime_waits_for_gateway_off_qt_thread() -> None:
    events: list[str] = []
    gateway = _Gateway(events=events)
    agent = _Agent(events)
    mcp = _Mcp()

    status = asyncio.run(_start_desktop_runtime(gateway, agent, mcp))

    assert status == "ready"
    assert gateway.started is True
    assert agent._gateway is gateway
    assert agent.started is True
    assert mcp.started is True
    assert events == ["gateway_start", "agent_start", "gateway_wait"]


def test_desktop_runtime_remains_available_without_gateway() -> None:
    gateway = _Gateway(missing=True)
    agent = _Agent()
    mcp = _Mcp()

    status = asyncio.run(_start_desktop_runtime(gateway, agent, mcp))

    assert status == "offline"
    assert agent._gateway is None
    assert agent.started is True
    assert mcp.started is True


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        ([], None),
        (["--auto-export"], None),
        (["--modality", "CXR"], Modality.CXR),
        (["--modality=cxr"], Modality.CXR),
        (["--config", "c.yaml", "--modality", "EKG"], Modality.EKG),
    ],
)
def test_requested_modality_reads_the_command_line(argv, expected) -> None:
    assert _requested_modality(argv, [Modality.EKG, Modality.CXR]) is expected


@pytest.mark.parametrize(
    "argv", [["--modality"], ["--modality", "MRI"], ["--modality=CT_BRAIN"]]
)
def test_requested_modality_never_falls_back_to_the_default(argv) -> None:
    with pytest.raises(SystemExit, match="Unsupported --modality"):
        _requested_modality(argv, [Modality.EKG, Modality.CXR])


def test_desktop_acceptance_passes_the_modality_to_the_app() -> None:
    script = Path(__file__).resolve().parents[2] / "scripts/run-desktop-acceptance.py"
    source = script.read_text(encoding="utf-8")
    assert '*(["--modality", args.modality] if args.modality else []),' in source

"""Wiring tests for the commands that bring the remaining SDK methods to the CLI.

The table rows are checked against a recording client: each command must call the right SDK
method with the right positional args and keywords, and nothing it was not given. The
contract tests in tests/build already prove those keywords exist on the real signatures; this
proves the CLI actually sends them. The composites that upload raw audio or parse a file go
through the real SDK under respx, because the request body is the thing that can go wrong.
"""

from __future__ import annotations

import inspect
import json
import re
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import httpx
import pytest
import respx
from typer.testing import CliRunner

from onepin._cli import _dispatch
from onepin._cli.main import app
from onepin.client import OnePinClient

runner = CliRunner()
_BASE = "https://api.onepin.ai"
_META = {"request_id": "01JTEST00000000000000000000", "timestamp": "2025-01-01T00:00:00Z"}
_TS = "2025-01-01T00:00:00Z"


_REAL_CLIENT = OnePinClient(token="op_live_test")


def _real_signature(path: str) -> inspect.Signature | None:
    obj: Any = _REAL_CLIENT
    for part in path.split("."):
        obj = getattr(obj, part, None)
        if obj is None:
            return None
    return inspect.signature(obj) if inspect.ismethod(obj) else None


class _Recorder:
    """Stands in for the SDK client: any attribute path is callable and records the call.

    A path that names a real SDK method takes that method's signature, both as what the
    dispatcher inspects and as what a call must bind to. Accepting any call shape would pass a
    keyword-only parameter sent positionally, which the real client rejects with ``TypeError``
    on every invocation.
    """

    def __init__(self, calls: list[tuple[str, tuple, dict]], path: str = "") -> None:
        self._calls = calls
        self._path = path

    def __getattr__(self, name: str) -> _Recorder:
        if name.startswith("_"):
            raise AttributeError(name)
        return _Recorder(self._calls, f"{self._path}.{name}" if self._path else name)

    @property
    def __signature__(self) -> inspect.Signature | None:
        return _real_signature(self._path)

    def __call__(self, *args: Any, **kwargs: Any) -> SimpleNamespace:
        signature = self.__signature__
        if signature is not None:
            signature.bind(*args, **kwargs)
        self._calls.append((self._path, args, kwargs))
        return SimpleNamespace(data=[{"id": "x-1"}], pagination=SimpleNamespace(total=1, limit=50))


@pytest.fixture
def calls(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, tuple, dict]]:
    recorded: list[tuple[str, tuple, dict]] = []
    monkeypatch.setattr(_dispatch, "get_client", lambda: _Recorder(recorded))
    return recorded


def _invoke(*argv: str):
    return runner.invoke(app, ["--api-key", "op_live_x", *argv, "--json"])


_ANSI = re.compile(r"\x1b\[[0-9;]*m")
_BOX = re.compile(r"[\u2500-\u257f]")


def _flat(text: str) -> str:
    """Error text as one line: no ANSI, no panel borders, single spaces.

    A usage error is drawn in a Rich panel sized to the terminal, so a message can wrap with a
    border in the middle; and under CI color is on, which splits every `--flag` into two spans.
    """
    return " ".join(_BOX.sub(" ", _ANSI.sub("", text)).split())


_CASES = [
    (
        ["dictionary", "list", "--locale", "en-us,ko-kr", "--type", "brand", "--sort", "word", "--order", "asc"],
        "dictionary.list_dictionary_entries",
        (),
        {"locale": ["en-us", "ko-kr"], "type": ["brand"], "sort": "word", "order": "asc"},
    ),
    (
        ["dictionary", "search", "acme", "--locale", "ko-kr"],
        "dictionary.search_dictionary_entries",
        (),
        {"search": "acme", "locale": ["ko-kr"]},
    ),
    (["dictionary", "languages"], "dictionary.list_dictionary_languages", (), {}),
    (
        ["dictionary", "create", "--word", "Onepin", "--locale", "en-us", "--ipa", "wʌnpɪn", "--type", "brand"],
        "dictionary.create_dictionary_entry",
        (),
        {"word": "Onepin", "locale": "en-us", "ipa": "wʌnpɪn", "type": "brand"},
    ),
    (["dictionary", "update", "e-1", "--ipa", "wʌn"], "dictionary.update_dictionary_entry", ("e-1",), {"ipa": "wʌn"}),
    (["dictionary", "delete", "e-1", "--yes"], "dictionary.delete_dictionary_entry", ("e-1",), {}),
    (
        ["dictionary", "suggest", "Onepin", "--locale", "en-us"],
        "dictionary.suggest_pronunciations",
        (),
        {"word": "Onepin", "locale": "en-us"},
    ),
    (
        ["dictionary", "preview", "--ipa", "wʌnpɪn", "--locale", "en-us"],
        "dictionary.preview_pronunciation",
        (),
        {"ipa": "wʌnpɪn", "locale": "en-us"},
    ),
    (["dictionary", "recognize", "up-1"], "dictionary.recognize_pronunciation", (), {"upload_id": "up-1"}),
    (
        ["dictionary", "scan", "--script", "Hello Onepin", "--locale", "en-us"],
        "dictionary.scan_script_for_dictionary_entries",
        (),
        {"script_text": "Hello Onepin", "locale": "en-us"},
    ),
    (
        ["workflows", "facets", "--created-by", "u-1", "--exclude-empty", "--status", "completed"],
        "workflows.get_workflow_facets",
        (),
        {"created_by": "u-1", "exclude_empty": True, "status": "completed"},
    ),
    (["workflows", "markdown", "wf-1"], "workflows.get_workflow_markdown", ("wf-1",), {}),
    (
        ["workflows", "dictionary-exclusions", "wf-1"],
        "workflows.get_workflow_dictionary_exclusions",
        ("wf-1",),
        {},
    ),
    (
        ["workflows", "set-dictionary-exclusions", "wf-1", "--entries", "e-1,e-2"],
        "workflows.replace_workflow_dictionary_exclusions",
        ("wf-1",),
        {"entry_ids": ["e-1", "e-2"]},
    ),
    (
        ["workflows", "runs", "facets", "wf-1", "--status", "failed"],
        "workflows.get_run_facets",
        ("wf-1",),
        {"status": "failed"},
    ),
    (
        ["workflows", "runs", "redo-line", "wf-1", "run-1", "line-1"],
        "workflows.redo_run_line",
        ("wf-1", "run-1", "line-1"),
        {},
    ),
    (
        ["workflows", "runs", "redo-line-estimate", "wf-1", "run-1", "line-1"],
        "workflows.estimate_run_line_redo",
        ("wf-1", "run-1", "line-1"),
        {},
    ),
    (
        ["workflows", "runs", "audio-url", "wf-1", "run-1", "a-1"],
        "workflows.get_run_audio_url",
        ("wf-1", "run-1", "a-1"),
        {},
    ),
    (
        [
            "voices",
            "recommend",
            "--language",
            "ko-kr",
            "--limit",
            "3",
            "--style",
            "calm narrator",
            "--gender",
            "female",
            "--exclude",
            "v-1,v-2",
            "--offer-round",
            "2",
            "--provider",
            "elevenlabs",
        ],
        "voices.recommend_voices",
        (),
        {
            "language": "ko-kr",
            "limit": 3,
            "style": "calm narrator",
            "gender": ["female"],
            "exclude": ["v-1", "v-2"],
            "offer_round": 2,
            "provider": ["elevenlabs"],
        },
    ),
    (["voices", "clip-from-media", "up-1"], "voices.clip_from_media", (), {"upload_id": "up-1"}),
    (["uploads", "playback", "up-1"], "uploads.playback", ("up-1",), {}),
    (["uploads", "transcribe-estimate", "up-1"], "uploads.estimate_upload_transcription", ("up-1",), {}),
    (
        ["uploads", "transcribe", "up-1", "--max-credits", "12", "--language", "ko"],
        "uploads.transcribe_upload",
        ("up-1",),
        {"max_credits": 12, "language": "ko"},
    ),
    (["workspace", "credits", "ws-1"], "workspaces.get_workspace_credits", ("ws-1",), {}),
    (["workspace", "plan", "ws-1"], "workspaces.get_workspace_plan_limits", ("ws-1",), {}),
    (["workspace", "subscription", "ws-1"], "workspaces.get_workspace_subscription", ("ws-1",), {}),
    (["workspace", "slug-available", "acme"], "workspaces.slug_available", (), {"slug": "acme"}),
    (["account", "set-timezone", "Asia/Seoul"], "users.update_current_timezone", (), {"timezone": "Asia/Seoul"}),
]


@pytest.mark.parametrize(("argv", "method", "args", "kwargs"), _CASES, ids=lambda v: v if isinstance(v, str) else None)
def test_command_calls_its_sdk_method(calls, tmp_home, argv, method, args, kwargs) -> None:
    result = _invoke(*argv)

    assert result.exit_code == 0, result.output
    assert len(calls) == 1, calls
    called, called_args, called_kwargs = calls[0]
    assert called == method
    assert called_args == args
    # Everything given reached the SDK, and an omitted flag was not sent as a None that would
    # clear a stored field (update) or narrow a filter.
    assert {key: called_kwargs[key] for key in kwargs} == kwargs
    assert None not in called_kwargs.values()


def test_update_sends_only_the_fields_given(calls, tmp_home) -> None:
    assert _invoke("dictionary", "update", "e-1", "--type", "brand").exit_code == 0

    _, _, kwargs = calls[0]
    assert set(kwargs) == {"type"}


def test_scan_reads_the_script_from_a_file(calls, tmp_home, tmp_path: Path) -> None:
    script = tmp_path / "script.txt"
    script.write_text("Line one.\nLine two with Onepin.\n", encoding="utf-8")

    result = _invoke("dictionary", "scan", "--script", f"@{script}", "--locale", "en-us")

    assert result.exit_code == 0, result.output
    assert calls[0][2]["script_text"] == "Line one.\nLine two with Onepin.\n"


def test_scan_reports_a_missing_script_file(calls, tmp_home, tmp_path: Path) -> None:
    result = _invoke("dictionary", "scan", "--script", f"@{tmp_path / 'nope.txt'}", "--locale", "en-us")

    assert result.exit_code == 1
    assert not calls


def test_empty_entries_clears_the_exclusions(calls, tmp_home) -> None:
    result = _invoke("workflows", "set-dictionary-exclusions", "wf-1", "--entries", "")

    assert result.exit_code == 0, result.output
    assert calls[0][2]["entry_ids"] == []


def test_exclusions_require_the_complete_set(calls, tmp_home) -> None:
    """Omitting --entries must not be read as "clear everything"."""
    result = _invoke("workflows", "set-dictionary-exclusions", "wf-1")

    assert result.exit_code == 2
    assert not calls


def test_transcribe_requires_a_credit_ceiling(calls, tmp_home) -> None:
    result = _invoke("uploads", "transcribe", "up-1")

    assert result.exit_code == 2
    assert not calls


# === composites through the real SDK =====================================================

_SIMILAR_ROW = {
    "id": "voice-1",
    "name": "Haneul",
    "provider": "elevenlabs",
    "provider_voice_id": "pv-1",
    "is_active": True,
    "created_at": _TS,
    "updated_at": _TS,
    "similarity_score": 0.91,
}


class TestSimilarToAudio:
    @respx.mock
    def test_clip_is_the_raw_body(self, tmp_home, tmp_path: Path) -> None:
        clip = tmp_path / "clip.mp3"
        clip.write_bytes(b"ID3\x00fake-audio")
        route = respx.post(f"{_BASE}/api/v1/voices/similar-by-audio").mock(
            return_value=httpx.Response(200, json={"data": [_SIMILAR_ROW], "meta": _META, "pagination": {"limit": 10}})
        )

        result = _invoke("voices", "similar-to-audio", "--file", str(clip), "--limit", "5", "--language", "en-us,ko-kr")

        assert result.exit_code == 0, result.output
        request = route.calls.last.request
        assert request.content == b"ID3\x00fake-audio"
        assert request.url.params["limit"] == "5"
        assert request.url.params.get_list("language") == ["en-us", "ko-kr"]
        assert json.loads(result.output)[0]["similarity_score"] == 0.91

    @respx.mock
    def test_table_output(self, tmp_home, tmp_path: Path) -> None:
        clip = tmp_path / "clip.wav"
        clip.write_bytes(b"RIFFfake")
        respx.post(f"{_BASE}/api/v1/voices/similar-by-audio").mock(
            return_value=httpx.Response(200, json={"data": [_SIMILAR_ROW], "meta": _META, "pagination": {"limit": 10}})
        )

        result = runner.invoke(
            app, ["--api-key", "op_live_x", "--no-color", "voices", "similar-to-audio", "--file", str(clip)]
        )

        assert result.exit_code == 0, result.output
        assert "Haneul" in result.output
        assert "0.91" in result.output

    def test_missing_file_is_reported(self, tmp_home, tmp_path: Path) -> None:
        result = _invoke("voices", "similar-to-audio", "--file", str(tmp_path / "nope.mp3"))

        assert result.exit_code == 1
        assert "nope.mp3" in result.output


class TestMeasurePace:
    _BODY = {"data": {"speech_seconds": 12.5, "timeline": [], "pace": 1.08}, "meta": _META}

    @respx.mock
    def test_clip_is_the_raw_body(self, tmp_home, tmp_path: Path) -> None:
        clip = tmp_path / "clip.m4a"
        clip.write_bytes(b"fake-m4a")
        route = respx.post(f"{_BASE}/api/v1/voices/audio-pace").mock(return_value=httpx.Response(200, json=self._BODY))

        result = _invoke("voices", "measure-pace", "--file", str(clip))

        assert result.exit_code == 0, result.output
        assert route.calls.last.request.content == b"fake-m4a"
        assert json.loads(result.output)["pace"] == 1.08

    @respx.mock
    def test_text_output(self, tmp_home, tmp_path: Path) -> None:
        clip = tmp_path / "clip.m4a"
        clip.write_bytes(b"fake-m4a")
        respx.post(f"{_BASE}/api/v1/voices/audio-pace").mock(return_value=httpx.Response(200, json=self._BODY))

        result = runner.invoke(app, ["--api-key", "op_live_x", "voices", "measure-pace", "--file", str(clip)])

        assert result.exit_code == 0, result.output
        assert "speech_seconds: 12.5" in result.output


def _entry(word: str, locale: str) -> dict:
    return {
        "id": f"e-{word}",
        "word": word,
        "locale": locale,
        "uses_count": 0,
        "created_at": _TS,
        "updated_at": _TS,
    }


class TestDictionaryImport:
    def _route(self, skipped: list | None = None) -> respx.Route:
        body = {
            "data": {"created": [_entry("Onepin", "en-us")], "skipped": skipped or []},
            "meta": _META,
        }
        return respx.post(f"{_BASE}/api/v1/dictionary/bulk").mock(return_value=httpx.Response(200, json=body))

    @respx.mock
    def test_csv_rows_become_entries(self, tmp_home, tmp_path: Path) -> None:
        route = self._route()
        csv_file = tmp_path / "entries.csv"
        # A BOM, blank optional cells and surrounding spaces, the way a spreadsheet exports them.
        csv_file.write_text(
            "\ufeffword,locale,ipa,type,description\nOnepin, en-us ,wʌnpɪn,brand,\nPodonos,en-us,,,\n",
            encoding="utf-8",
        )

        result = _invoke("dictionary", "import", "--file", str(csv_file))

        assert result.exit_code == 0, result.output
        assert json.loads(route.calls.last.request.content)["entries"] == [
            {"word": "Onepin", "locale": "en-us", "ipa": "wʌnpɪn", "type": "brand"},
            {"word": "Podonos", "locale": "en-us"},
        ]

    @respx.mock
    def test_json_array_becomes_entries(self, tmp_home, tmp_path: Path) -> None:
        route = self._route()
        json_file = tmp_path / "entries.json"
        json_file.write_text(json.dumps([{"word": "Onepin", "locale": "en-us", "ipa": None}]), encoding="utf-8")

        result = _invoke("dictionary", "import", "--file", str(json_file))

        assert result.exit_code == 0, result.output
        assert json.loads(route.calls.last.request.content)["entries"] == [{"word": "Onepin", "locale": "en-us"}]

    @respx.mock
    def test_skips_are_reported_with_one_based_entry_numbers(self, tmp_home, tmp_path: Path) -> None:
        self._route(skipped=[{"index": 1, "word": "Podonos", "locale": "en-us", "reason": "duplicate"}])
        csv_file = tmp_path / "entries.csv"
        csv_file.write_text("word,locale\nOnepin,en-us\nPodonos,en-us\n", encoding="utf-8")

        result = runner.invoke(app, ["--api-key", "op_live_x", "dictionary", "import", "--file", str(csv_file)])

        assert result.exit_code == 0, result.output
        assert "Created 1 entries; skipped 1." in result.output
        assert "entry 2: Podonos (en-us) -- duplicate" in result.output

    @pytest.mark.parametrize(
        ("name", "content", "message"),
        [
            ("unknown.csv", "word,locale,pronunciation\nOnepin,en-us,x\n", "unknown field(s) pronunciation"),
            ("missing.csv", "word,locale\nOnepin,\n", "missing locale"),
            ("ragged.csv", "word,locale\nOnepin,en-us,extra\n", "more cells than header columns"),
            ("empty.csv", "word,locale\n", "has no entries"),
            ("bad.json", "{not json", "not valid JSON"),
            ("object.json", '{"word": "Onepin"}', "array of objects"),
        ],
    )
    @respx.mock
    def test_bad_files_are_usage_errors_before_any_request(self, tmp_home, tmp_path: Path, name, content, message):
        route = self._route()
        path = tmp_path / name
        path.write_text(content, encoding="utf-8")

        result = runner.invoke(
            app, ["--api-key", "op_live_x", "--no-color", "dictionary", "import", "--file", str(path)]
        )

        assert result.exit_code == 2, result.output
        assert message in _flat(result.output)
        assert not route.called

    def test_unreadable_file_is_a_usage_error(self, tmp_home, tmp_path: Path) -> None:
        result = runner.invoke(
            app, ["--api-key", "op_live_x", "dictionary", "import", "--file", str(tmp_path / "nope.csv")]
        )

        assert result.exit_code == 2

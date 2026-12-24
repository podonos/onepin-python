"""respx tests for the voice/workflow/run filters and run options exposed on the CLI.

Each test asserts on the request that actually leaves the process, so a flag that parses but
never reaches the wire (wrong dest, dropped default, list where the SDK wants a string) fails.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import httpx
import respx
from typer.testing import CliRunner

from onepin._cli.main import app

runner = CliRunner()
_BASE = "https://api.onepin.ai"
_META = {"request_id": "01JTEST00000000000000000000", "timestamp": "2025-01-01T00:00:00Z"}
_TS = "2025-01-01T00:00:00Z"

_WORKFLOW_ROW = {
    "id": "wf-1",
    "user_id": "u",
    "name": "Alpha",
    "name_source": "user",
    "description": None,
    "created_at": _TS,
    "updated_at": _TS,
    "last_activity_at": _TS,
    "runs_count": 2,
    "last_run_at": None,
    "last_run_status": "completed",
}
_RUN_ROW = {"id": "run-1", "status": "completed", "run_number": 1, "created_at": _TS}
_RUN_JSON = {
    "id": "run-1",
    "workflow_id": "wf-1",
    "status": "running",
    "run_number": 1,
    "total_nodes": 1,
    "total_steps": 1,
    "finished_steps": 0,
    "token_cost": 0,
    "created_at": _TS,
    "updated_at": _TS,
    "has_export": False,
}
_UPLOAD_ROW = {
    "id": "up-1",
    "user_id": "u",
    "filename": "take.wav",
    "category": "audio",
    "content_type": "audio/wav",
    "status": "confirmed",
    "created_at": _TS,
    "updated_at": _TS,
}
_VOICE_ROW = {
    "id": "voice-1",
    "name": "Haneul",
    "provider": "elevenlabs",
    "provider_voice_id": "pv-1",
    "is_active": True,
    "created_at": _TS,
    "updated_at": _TS,
}
_FACETS = dict.fromkeys(
    ("providers", "models", "languages", "genders", "ages", "energies", "categories", "accents", "controls"), []
)
_ESTIMATE = {
    "min_credits": 1,
    "expected_credits": 1,
    "max_credits": 2,
    "breakdown": [],
    "current_balance": 10,
    "deficit_at_max": 0,
    "can_run": True,
}


_ANSI = re.compile(r"\x1b\[[0-9;]*m")


def _plain(text: str) -> str:
    """Output without ANSI styling: with color on (as under CI) Rich splits each `--flag` into two spans."""
    return _ANSI.sub("", text)


def _invoke(*argv: str):
    return runner.invoke(app, ["--api-key", "op_live_x", *argv])


def _counted(rows: list) -> httpx.Response:
    return httpx.Response(200, json={"data": rows, "meta": _META, "pagination": {"limit": 50, "total": len(rows)}})


def _params(route: respx.Route) -> dict[str, list[str]]:
    params = route.calls.last.request.url.params
    return {key: params.get_list(key) for key in params}


def _body(route: respx.Route) -> dict:
    return json.loads(route.calls.last.request.content)


class TestWorkflowListFilters:
    @respx.mock
    def test_member_and_creation_filters_reach_the_query(self, tmp_home) -> None:
        route = respx.get(f"{_BASE}/api/v1/workflows").mock(return_value=_counted([_WORKFLOW_ROW]))

        result = _invoke(
            "workflows",
            "list",
            "--created-by",
            "u-1,u-2",
            "--touched-by",
            "u-3",
            "--created-after",
            "2025-01-01T00:00:00Z",
            "--created-before",
            "2025-02-01T00:00:00Z",
            "--exclude-empty",
            "--json",
        )

        assert result.exit_code == 0, result.output
        params = _params(route)
        # One comma-joined value, not a repeated key: the SDK keyword is a single string.
        assert params["created_by"] == ["u-1,u-2"]
        assert params["touched_by"] == ["u-3"]
        assert params["exclude_empty"] == ["true"]
        assert params["created_after"][0].startswith("2025-01-01T00:00:00")
        assert params["created_before"][0].startswith("2025-02-01T00:00:00")

    @respx.mock
    def test_exclude_empty_is_not_sent_by_default(self, tmp_home) -> None:
        route = respx.get(f"{_BASE}/api/v1/workflows").mock(return_value=_counted([_WORKFLOW_ROW]))

        result = _invoke("workflows", "list", "--json")

        assert result.exit_code == 0, result.output
        assert "exclude_empty" not in _params(route)


class TestWorkflowUploadsCategory:
    @respx.mock
    def test_category_reaches_the_query(self, tmp_home) -> None:
        route = respx.get(f"{_BASE}/api/v1/workflows/wf-1/uploads").mock(
            return_value=httpx.Response(200, json={"data": [_UPLOAD_ROW], "meta": _META, "pagination": {"limit": 50}})
        )

        result = _invoke("workflows", "uploads", "wf-1", "--category", "audio", "--json")

        assert result.exit_code == 0, result.output
        assert _params(route)["category"] == ["audio"]

    def test_unknown_category_is_a_usage_error(self, tmp_home) -> None:
        result = _invoke("workflows", "uploads", "wf-1", "--category", "video")

        assert result.exit_code == 2


class TestRunListFilters:
    @respx.mock
    def test_triggered_by_and_creation_window_reach_the_query(self, tmp_home) -> None:
        route = respx.get(f"{_BASE}/api/v1/workflows/wf-1/runs").mock(return_value=_counted([_RUN_ROW]))

        result = _invoke(
            "workflows",
            "runs",
            "list",
            "wf-1",
            "--triggered-by",
            "u-1,u-2",
            "--created-after",
            "2025-01-01T00:00:00Z",
            "--created-before",
            "2025-02-01T00:00:00Z",
            "--json",
        )

        assert result.exit_code == 0, result.output
        params = _params(route)
        assert params["triggered_by"] == ["u-1,u-2"]
        assert params["created_after"][0].startswith("2025-01-01T00:00:00")
        assert params["created_before"][0].startswith("2025-02-01T00:00:00")


class TestVoiceProfileFilters:
    _ARGV = ("--energy", "calm", "--control", "emotion", "--pace", "fast", "--min-naturalness", "4")

    @respx.mock
    def test_list_forwards_every_profile_filter(self, tmp_home) -> None:
        route = respx.get(f"{_BASE}/api/v1/voices").mock(return_value=_counted([_VOICE_ROW]))

        result = _invoke("voices", "list", *self._ARGV, "--json")

        assert result.exit_code == 0, result.output
        params = _params(route)
        assert params["energy"] == ["calm"]
        assert params["control"] == ["emotion"]
        assert params["pace"] == ["fast"]
        assert params["min_naturalness"] == ["4"]

    @respx.mock
    def test_facets_forwards_every_profile_filter(self, tmp_home) -> None:
        route = respx.get(f"{_BASE}/api/v1/voices/facets").mock(
            return_value=httpx.Response(200, json={"data": _FACETS, "meta": _META})
        )

        result = _invoke("voices", "facets", *self._ARGV, "--json")

        assert result.exit_code == 0, result.output
        params = _params(route)
        assert params["energy"] == ["calm"]
        assert params["control"] == ["emotion"]
        assert params["pace"] == ["fast"]
        assert params["min_naturalness"] == ["4"]

    def test_unknown_pace_is_a_usage_error(self, tmp_home) -> None:
        result = _invoke("voices", "list", "--pace", "brisk")

        assert result.exit_code == 2


class TestUploadDeleteIfUnreferenced:
    @respx.mock
    def test_flag_reaches_the_query(self, tmp_home) -> None:
        route = respx.delete(f"{_BASE}/api/v1/uploads/up-1").mock(
            return_value=httpx.Response(200, json={"data": {"deleted": False}, "meta": _META})
        )

        result = _invoke("uploads", "delete", "up-1", "--if-unreferenced", "--yes", "--json")

        assert result.exit_code == 0, result.output
        assert _params(route)["if_unreferenced"] == ["true"]

    @respx.mock
    def test_default_deletes_unconditionally(self, tmp_home) -> None:
        route = respx.delete(f"{_BASE}/api/v1/uploads/up-1").mock(
            return_value=httpx.Response(200, json={"data": {"deleted": True}, "meta": _META})
        )

        result = _invoke("uploads", "delete", "up-1", "--yes", "--json")

        assert result.exit_code == 0, result.output
        assert "if_unreferenced" not in _params(route)


class TestProviderModelVoiceLookup:
    @respx.mock
    def test_provider_voice_id_reaches_the_query(self, tmp_home) -> None:
        route = respx.get(f"{_BASE}/api/v1/providers/elevenlabs/models/eleven_v3/voices").mock(
            return_value=_counted([{"id": "v-1", "provider_voice_id": "pv-1", "name": "Alice"}])
        )

        result = _invoke("providers", "models", "voices", "elevenlabs", "eleven_v3", "--provider-voice-id", "pv-1")

        assert result.exit_code == 0, result.output
        assert _params(route)["provider_voice_id"] == ["pv-1"]


class TestRunDictionarySelection:
    def _routes(self) -> tuple[respx.Route, respx.Route]:
        preview = respx.post(f"{_BASE}/api/v1/workflows/wf-1/runs/preview").mock(
            return_value=httpx.Response(200, json={"data": _ESTIMATE, "meta": _META})
        )
        run = respx.post(f"{_BASE}/api/v1/workflows/wf-1/runs").mock(
            return_value=httpx.Response(202, json={"data": _RUN_JSON, "meta": _META})
        )
        return preview, run

    @respx.mock
    def test_mode_alone_rides_in_the_body(self, tmp_home) -> None:
        _, run = self._routes()

        result = _invoke("workflows", "run", "wf-1", "--dictionary", "none", "--json")

        assert result.exit_code == 0, result.output
        assert _body(run)["dictionary"]["mode"] == "none"
        assert not _body(run)["dictionary"].get("entry_ids")

    @respx.mock
    def test_entries_imply_selected(self, tmp_home) -> None:
        _, run = self._routes()

        result = _invoke("workflows", "run", "wf-1", "--dictionary-entries", "e-1, e-2", "--json")

        assert result.exit_code == 0, result.output
        assert _body(run)["dictionary"] == {"mode": "selected", "entry_ids": ["e-1", "e-2"]}

    @respx.mock
    def test_preview_prices_the_same_selection_the_run_sends(self, tmp_home) -> None:
        preview, run = self._routes()
        argv = ("--dictionary", "selected", "--dictionary-entries", "e-1")

        assert _invoke("workflows", "preview-run", "wf-1", *argv, "--json").exit_code == 0
        assert _invoke("workflows", "run", "wf-1", *argv, "--json").exit_code == 0

        assert preview.calls.last.request.content == run.calls.last.request.content

    @respx.mock
    def test_omitted_keeps_the_saved_settings(self, tmp_home) -> None:
        _, run = self._routes()

        assert _invoke("workflows", "run", "wf-1", "--json").exit_code == 0

        assert "dictionary" not in _body(run)

    @respx.mock
    def test_selected_without_entries_is_a_usage_error(self, tmp_home) -> None:
        _, run = self._routes()

        result = _invoke("workflows", "run", "wf-1", "--dictionary", "selected")

        assert result.exit_code == 2
        assert "--dictionary-entries" in _plain(result.output)
        assert not run.called

    @respx.mock
    def test_entries_with_another_mode_is_a_usage_error(self, tmp_home) -> None:
        preview, _ = self._routes()

        result = _invoke("workflows", "preview-run", "wf-1", "--dictionary", "all", "--dictionary-entries", "e-1")

        assert result.exit_code == 2
        assert not preview.called

    @respx.mock
    def test_blank_entries_is_a_usage_error(self, tmp_home) -> None:
        _, run = self._routes()

        result = _invoke("workflows", "run", "wf-1", "--dictionary-entries", " , ")

        assert result.exit_code == 2
        assert not run.called


class TestRunMaxOutcomeRates:
    def _run_route(self) -> respx.Route:
        return respx.post(f"{_BASE}/api/v1/workflows/wf-1/runs").mock(
            return_value=httpx.Response(202, json={"data": _RUN_JSON, "meta": _META})
        )

    @respx.mock
    def test_inline_json_rides_in_the_body(self, tmp_home) -> None:
        run = self._run_route()

        result = _invoke(
            "workflows", "run", "wf-1", "--max-outcome-rates", '{"operator_generator": 2, "validator_noise": null}'
        )

        assert result.exit_code == 0, result.output
        assert _body(run)["max_outcome_rates"] == {"operator_generator": 2.0, "validator_noise": None}

    @respx.mock
    def test_file_reference_is_read(self, tmp_home, tmp_path: Path) -> None:
        run = self._run_route()
        rates = tmp_path / "rates.json"
        rates.write_text('{"operator_generator": 0.5}', encoding="utf-8")

        result = _invoke("workflows", "run", "wf-1", "--max-outcome-rates", f"@{rates}")

        assert result.exit_code == 0, result.output
        assert _body(run)["max_outcome_rates"] == {"operator_generator": 0.5}

    @respx.mock
    def test_omitted_sends_nothing(self, tmp_home) -> None:
        run = self._run_route()

        assert _invoke("workflows", "run", "wf-1").exit_code == 0

        assert "max_outcome_rates" not in _body(run)

    @respx.mock
    def test_bad_values_are_usage_errors_before_any_request(self, tmp_home, tmp_path: Path) -> None:
        run = self._run_route()
        missing = tmp_path / "nope.json"

        for raw in (
            "{not json",
            "[1, 2]",
            '{"operator_generator": "cheap"}',
            '{"operator_generator": true}',
            f"@{missing}",
        ):
            result = _invoke("workflows", "run", "wf-1", "--max-outcome-rates", raw)
            assert result.exit_code == 2, (raw, result.output)

        assert not run.called


class TestDownloadFormat:
    _DOWNLOAD = f"{_BASE}/api/v1/workflows/wf-1/runs/run-1/download"

    def _routes(self) -> respx.Route:
        respx.get("https://s3.example.com/get").mock(return_value=httpx.Response(200, content=b"WAV"))
        return respx.get(self._DOWNLOAD).mock(
            return_value=httpx.Response(
                200,
                json={
                    "data": {"url": "https://s3.example.com/get?sig=x", "filename": "run.wav", "expires_at": _TS},
                    "meta": _META,
                },
            )
        )

    @respx.mock
    def test_format_reaches_the_query(self, tmp_home, tmp_path: Path) -> None:
        route = self._routes()
        out = tmp_path / "run.wav"

        result = _invoke("workflows", "runs", "download", "wf-1", "run-1", "--out", str(out), "--format", "single")

        assert result.exit_code == 0, result.output
        assert _params(route)["format"] == ["single"]
        assert out.read_bytes() == b"WAV"

    @respx.mock
    def test_default_sends_no_format(self, tmp_home, tmp_path: Path) -> None:
        route = self._routes()

        result = _invoke("workflows", "runs", "download", "wf-1", "run-1", "--out", str(tmp_path / "run.zip"))

        assert result.exit_code == 0, result.output
        assert "format" not in _params(route)

    def test_unknown_format_is_a_usage_error(self, tmp_home, tmp_path: Path) -> None:
        result = _invoke(
            "workflows", "runs", "download", "wf-1", "run-1", "--out", str(tmp_path / "x"), "--format", "mp3"
        )

        assert result.exit_code == 2

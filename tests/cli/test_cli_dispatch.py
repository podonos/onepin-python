"""CLI-level tests for table-driven commands via a fake client (monkeypatched get_client).

Covers, per representative command: happy path, ``--json``, not-authenticated, and an
``ApiError 404``. The dispatcher is exercised through the real Typer app + CliRunner.
"""

from __future__ import annotations

import datetime as dt

import pytest
from typer.testing import CliRunner

from onepin._cli import _dispatch
from onepin._cli.main import app
from onepin.core.api_error import ApiError
from onepin.core.pagination import SyncPager
from onepin.errors import NotFoundError

runner = CliRunner()
NOW = dt.datetime(2025, 1, 1, tzinfo=dt.timezone.utc)


def _pager(items: list) -> SyncPager:
    return SyncPager(get_next=None, has_next=False, items=items, response=None)


def _counted(total: int, items: list):
    """A counted-list envelope, the shape the real list endpoints return."""
    from onepin.types import ApiCountedListResponseWorkflowListItem
    from onepin.types.counted_pagination_meta import CountedPaginationMeta

    return ApiCountedListResponseWorkflowListItem(
        data=items,
        meta=_meta(),
        pagination=CountedPaginationMeta(limit=len(items), total=total),
    )


def _workflow_item():
    from onepin.types import WorkflowListItem

    return WorkflowListItem(
        id="wf-1",
        user_id="u",
        name="Alpha",
        name_source="user",
        description=None,
        created_at=NOW,
        updated_at=NOW,
        last_activity_at=NOW,
        runs_count=2,
        last_run_at=None,
        last_run_status="completed",
    )


def _workflow_out():
    from onepin.types import ApiResponseWorkflowOut, WorkflowOut

    wf = WorkflowOut(
        id="wf-1",
        user_id="u",
        name="Alpha",
        name_source="user",
        description="d",
        definition={"graph": {"nodes": [], "edges": []}, "execution": {}},
        created_at=NOW,
        updated_at=NOW,
        runs_count=2,
        last_run_at=None,
        last_run_status="completed",
    )
    return ApiResponseWorkflowOut(data=wf, meta=_meta())


def _dict_response(**data):
    from onepin.types import ApiResponseDict

    return ApiResponseDict(data=data, meta=_meta())


def _meta():
    from onepin.types.meta import Meta

    return Meta(request_id="req-1", timestamp=NOW)


def _uncounted(rows: list, *, limit: int = 50):
    """The real ``workflows uploads`` envelope: ``PaginationMeta``, which carries no ``total``.

    Built from the generated model on purpose. A hand-rolled ``SimpleNamespace`` with a ``total``
    on it passes assertions the API can never satisfy -- which is how a footer that cannot print
    for this endpoint was covered by a green test.
    """
    from onepin.types import ApiListResponseUploadOut
    from onepin.types.pagination_meta import PaginationMeta
    from onepin.types.upload_out import UploadOut

    uploads = [
        UploadOut(
            id=row["id"],
            user_id="u-1",
            workflow_id="wf-1",
            filename=row["filename"],
            category="script",
            content_type="text/plain",
            status="confirmed",
            created_at=NOW,
            updated_at=NOW,
        )
        for row in rows
    ]
    return ApiListResponseUploadOut(data=uploads, meta=_meta(), pagination=PaginationMeta(limit=limit))


class FakeRuns:
    raise_404 = False

    def __init__(self) -> None:
        self.step_calls: list[dict[str, object]] = []

    def cancel(self, workflow_id, run_id, **kw):
        if self.raise_404:
            raise NotFoundError(body={"error": {"code": "NOT_FOUND", "message": "gone"}})
        return _dict_response(cancelled=True, id=run_id)

    def steps(self, workflow_id, run_id, **kw):
        self.step_calls.append({"workflow_id": workflow_id, "run_id": run_id, **kw})
        return [{"id": "step-1", "node_id": "node-1", "status": "completed"}]


class FakeWorkflows:
    raise_404 = False
    counted_total: int | None = None
    counted_rows: int = 1

    def __init__(self) -> None:
        self.runs = FakeRuns()
        self.list_kwargs: dict[str, object] = {}
        self.uploads_kwargs: dict[str, object] = {}
        self.run_data_kwargs: dict[str, object] = {}

    def list(self, **kw):
        self.list_kwargs = kw
        if self.counted_total is not None:
            # Serve the slice the offset actually asks for, so a footer assertion means
            # something on pages after the first.
            offset = int(kw.get("offset") or 0)
            remaining = max(self.counted_total - offset, 0)
            rows = [_workflow_item() for _ in range(min(self.counted_rows, remaining))]
            return _counted(self.counted_total, rows)
        return _pager([_workflow_item()])

    upload_count = 1

    def list_workflow_uploads(self, workflow_id, **kw):
        self.uploads_kwargs = {"workflow_id": workflow_id, **kw}
        rows = [{"id": f"up-{i}", "filename": f"script-{i}.txt"} for i in range(self.upload_count)]
        return _uncounted(rows, limit=kw.get("limit") or 50)

    def get_run_data(self, workflow_id, run_id, **kw):
        self.run_data_kwargs = {"workflow_id": workflow_id, "run_id": run_id, **kw}
        return _dict_response(rows=[])

    def get(self, workflow_id, **kw):
        if self.raise_404:
            raise NotFoundError(body={"error": {"code": "NOT_FOUND", "message": "gone"}})
        return _workflow_out()

    def delete_workflow(self, workflow_id, **kw):
        if self.raise_404:
            raise NotFoundError(body={"error": {"code": "NOT_FOUND", "message": "gone"}})
        return _dict_response(deleted=True, id=workflow_id)


class FakeWorkspaces:
    def __init__(self) -> None:
        self.update_kwargs: dict[str, object] = {}

    def update_workspace(self, workspace_id, **kw):
        self.update_kwargs = {"workspace_id": workspace_id, **kw}
        return _dict_response(id=workspace_id)


class FakeClient:
    def __init__(self) -> None:
        self.workflows = FakeWorkflows()
        self.workspaces = FakeWorkspaces()


@pytest.fixture
def fake_client(monkeypatch: pytest.MonkeyPatch) -> FakeClient:
    client = FakeClient()
    monkeypatch.setattr(_dispatch, "get_client", lambda: client)
    return client


def _invoke(argv: list[str], *, key: bool = True):
    prefix = ["--api-key", "op_live_x"] if key else []
    return runner.invoke(app, [*prefix, *argv])


class TestPagerMode:
    def test_happy(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["--no-color", "workflows", "list"])
        assert result.exit_code == 0, result.output
        assert "Alpha" in result.output

    def test_json(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "list", "--json"])
        assert result.exit_code == 0, result.output
        assert '"id": "wf-1"' in result.output

    def test_sdk_pager_renders_only_the_requested_page(self, fake_client: FakeClient, tmp_home) -> None:
        item = _workflow_item()
        response = _counted(42, [item])

        def unexpected_next_page():
            raise AssertionError("the CLI must not auto-fetch the next SDK page")

        fake_client.workflows.list = lambda **_kw: SyncPager(
            get_next=unexpected_next_page,
            has_next=True,
            items=[item],
            response=response,
        )

        result = _invoke(["--no-color", "workflows", "list"])

        assert result.exit_code == 0, result.output
        assert "Alpha" in result.output
        assert "Showing 1 of 42." in result.output


class TestDataMode:
    def test_happy(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["--no-color", "workflows", "show", "wf-1"])
        assert result.exit_code == 0, result.output
        assert "Alpha" in result.output

    def test_json(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "show", "wf-1", "--json"])
        assert result.exit_code == 0, result.output
        assert '"name": "Alpha"' in result.output

    def test_not_found_maps_to_exit_1(self, fake_client: FakeClient, tmp_home) -> None:
        fake_client.workflows.raise_404 = True
        result = _invoke(["workflows", "show", "wf-1"])
        assert result.exit_code == 1
        assert "NOT_FOUND" in result.output


class TestActionMode:
    def test_delete_text(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "delete", "wf-1", "--yes"])
        assert result.exit_code == 0, result.output
        assert "Deleted workflow wf-1" in result.output

    def test_delete_json(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "delete", "wf-1", "--yes", "--json"])
        assert result.exit_code == 0, result.output
        assert '"ok": true' in result.output

    def test_delete_404_idempotent_under_yes(self, fake_client: FakeClient, tmp_home) -> None:
        fake_client.workflows.raise_404 = True
        result = _invoke(["workflows", "delete", "wf-1", "--yes"])
        assert result.exit_code == 0, result.output
        assert "Deleted workflow wf-1" in result.output


class TestNonDeleteDestructive404:
    """Idempotent-404 is delete-only. cancel/remove/revoke must surface 404, not fake success."""

    def test_cancel_404_under_yes_surfaces_error(self, fake_client: FakeClient, tmp_home) -> None:
        fake_client.workflows.runs.raise_404 = True
        result = _invoke(["workflows", "runs", "cancel", "wf-1", "run-x", "--yes"])
        assert result.exit_code == 1, result.output
        assert "NOT_FOUND" in result.output
        assert "cancelled" not in result.output.lower()


class TestWorkflowRunSteps:
    def test_omits_optional_filters_by_default(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "runs", "steps", "wf-1", "run-1", "--json"])

        assert result.exit_code == 0, result.output
        assert fake_client.workflows.runs.step_calls == [{"workflow_id": "wf-1", "run_id": "run-1"}]
        assert '"id": "step-1"' in result.output

    @pytest.mark.parametrize(
        ("flag", "value", "expected"),
        [
            ("--include-result", None, {"include_result": True}),
            ("--node-type", "operator_generator", {"node_type": "operator_generator"}),
            ("--node-id", "node-7", {"node_id": "node-7"}),
        ],
    )
    def test_forwards_each_optional_filter(
        self,
        fake_client: FakeClient,
        tmp_home,
        flag: str,
        value: str | None,
        expected: dict[str, object],
    ) -> None:
        option = [flag] if value is None else [flag, value]
        result = _invoke(["workflows", "runs", "steps", "wf-1", "run-1", *option, "--json"])

        assert result.exit_code == 0, result.output
        assert fake_client.workflows.runs.step_calls == [{"workflow_id": "wf-1", "run_id": "run-1", **expected}]

    def test_forwards_combined_filters(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(
            [
                "workflows",
                "runs",
                "steps",
                "wf-1",
                "run-1",
                "--include-result",
                "--node-type",
                "validator_error_rate",
                "--node-id",
                "node-7",
                "--json",
            ]
        )

        assert result.exit_code == 0, result.output
        assert fake_client.workflows.runs.step_calls == [
            {
                "workflow_id": "wf-1",
                "run_id": "run-1",
                "include_result": True,
                "node_type": "validator_error_rate",
                "node_id": "node-7",
            }
        ]

    def test_node_type_rejects_unknown_value(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "runs", "steps", "wf-1", "run-1", "--node-type", "not-a-node", "--json"])

        assert result.exit_code == 2
        assert fake_client.workflows.runs.step_calls == []


class TestNotAuthenticated:
    def test_no_creds_exit_1(self, tmp_home) -> None:
        # No flag, no env, no file -> get_client raises OnePinAuthError.
        result = runner.invoke(app, ["workflows", "list"])
        assert result.exit_code == 1
        assert "NOT_AUTHENTICATED" in result.output

    def test_no_creds_json(self, tmp_home) -> None:
        result = runner.invoke(app, ["workflows", "list", "--json"])
        assert result.exit_code == 1
        assert '"code": "NOT_AUTHENTICATED"' in result.output


class TestDestructiveConfirm:
    def test_delete_without_yes_aborts(self, fake_client: FakeClient, tmp_home) -> None:
        # No --yes, no input -> confirm aborts (exit 1) and never calls the SDK.
        result = runner.invoke(app, ["--api-key", "op_live_x", "workflows", "delete", "wf-1"], input="n\n")
        assert result.exit_code == 1

    def test_delete_confirm_yes_proceeds(self, fake_client: FakeClient, tmp_home) -> None:
        result = runner.invoke(app, ["--api-key", "op_live_x", "workflows", "delete", "wf-1"], input="y\n")
        assert result.exit_code == 0, result.output
        assert "Deleted workflow wf-1" in result.output

    def test_delete_json_without_yes_returns_structured_error(self, fake_client: FakeClient, tmp_home) -> None:
        """--json without --yes must NOT prompt; must emit JSON error envelope + exit 1."""
        result = _invoke(["--json", "workflows", "delete", "wf-1"])
        assert result.exit_code == 1
        # stdout must be empty (no prompt text corrupting the machine-readable contract)

        # CliRunner mixes stdout/stderr; check the output contains the structured error
        assert "CONFIRMATION_REQUIRED" in result.output
        assert "Pass --yes" in result.output


class TestLimitValidation:
    def test_limit_zero_is_usage_error(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "list", "--limit", "0"])
        assert result.exit_code == 2


class TestOffsetPaging:
    def test_offset_is_forwarded(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["--no-color", "workflows", "list", "--offset", "50"])
        assert result.exit_code == 0, result.output
        assert fake_client.workflows.list_kwargs["offset"] == 50

    def test_offset_omitted_when_not_passed(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["--no-color", "workflows", "list"])
        assert result.exit_code == 0, result.output
        assert fake_client.workflows.list_kwargs.get("offset") is None

    def test_negative_offset_is_usage_error(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "list", "--offset", "-1"])
        assert result.exit_code == 2

    def test_footer_reports_total_and_remainder(self, fake_client: FakeClient, tmp_home) -> None:
        fake_client.workflows.counted_total = 42
        result = _invoke(["--no-color", "workflows", "list"])
        assert result.exit_code == 0, result.output
        assert "Showing 1 of 42." in result.output
        assert "41 more" in result.output

    def test_footer_omits_remainder_when_complete(self, fake_client: FakeClient, tmp_home) -> None:
        fake_client.workflows.counted_total = 1
        result = _invoke(["--no-color", "workflows", "list"])
        assert result.exit_code == 0, result.output
        assert "Showing 1 of 1." in result.output
        assert "more" not in result.output

    def test_footer_remainder_counts_from_the_offset(self, fake_client: FakeClient, tmp_home) -> None:
        """The remainder is what is left *after this page*, not after its row count.

        Counting from `shown` alone makes every page past the first re-advertise the rows
        already walked, so a caller paging until the remainder is zero never terminates.
        """
        fake_client.workflows.counted_total = 42
        fake_client.workflows.counted_rows = 10
        result = _invoke(["--no-color", "workflows", "list", "--offset", "30"])
        assert result.exit_code == 0, result.output
        assert "Showing 10 of 42." in result.output
        assert "2 more" in result.output

    def test_footer_on_the_last_page_says_no_more(self, fake_client: FakeClient, tmp_home) -> None:
        fake_client.workflows.counted_total = 42
        fake_client.workflows.counted_rows = 10
        result = _invoke(["--no-color", "workflows", "list", "--offset", "40"])
        assert result.exit_code == 0, result.output
        assert "Showing 2 of 42." in result.output
        assert "more" not in result.output

    def test_footer_past_the_end_does_not_advertise_a_full_set(self, fake_client: FakeClient, tmp_home) -> None:
        fake_client.workflows.counted_total = 42
        result = _invoke(["--no-color", "workflows", "list", "--offset", "90"])
        assert result.exit_code == 0, result.output
        assert "Showing 0 of 42." in result.output
        assert "more" not in result.output

    def test_json_payload_stays_a_bare_array(self, fake_client: FakeClient, tmp_home) -> None:
        """The --json shape is the agent contract: rows only, no footer, no envelope."""
        import json as _json

        fake_client.workflows.counted_total = 42
        result = _invoke(["workflows", "list", "--json"])
        assert result.exit_code == 0, result.output
        assert "Showing" not in result.output
        assert isinstance(_json.loads(result.output), list)


class TestApiErrorMapping:
    def test_generic_api_error(self, fake_client: FakeClient, tmp_home, monkeypatch) -> None:
        def boom(workflow_id, **kw):
            raise ApiError(status_code=500, body={"error": {"code": "SERVER_ERROR", "message": "boom"}})

        monkeypatch.setattr(fake_client.workflows, "get", boom)
        result = _invoke(["workflows", "show", "wf-1"])
        assert result.exit_code == 1
        assert "SERVER_ERROR" in result.output


class TestTriStateBooleanFlags:
    """A boolean whose ``False`` means something must be able to send it.

    ``has_failed_run=false`` is its own filter (workflows that have *never* failed), and
    ``routing_llm_fit=false`` is a stored setting being turned off. A plain on-switch cannot
    express either -- it collapses "off" into "not asked" -- so these flags declare an
    off-switch and default to None.
    """

    def test_on_forwards_true(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "list", "--has-failed-run", "--json"])
        assert result.exit_code == 0, result.output
        assert fake_client.workflows.list_kwargs["has_failed_run"] is True

    def test_off_forwards_false(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "list", "--no-has-failed-run", "--json"])
        assert result.exit_code == 0, result.output
        assert fake_client.workflows.list_kwargs["has_failed_run"] is False

    def test_absent_is_not_forwarded(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "list", "--json"])
        assert result.exit_code == 0, result.output
        assert "has_failed_run" not in fake_client.workflows.list_kwargs

    def test_plain_switch_still_omits_its_default(self, fake_client: FakeClient, tmp_home) -> None:
        """--include-definition has no meaningful False, so it stays a plain on-switch."""
        result = _invoke(["workflows", "list", "--json"])
        assert result.exit_code == 0, result.output
        assert "include_definition" not in fake_client.workflows.list_kwargs

    def test_plain_switch_forwards_true(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "list", "--include-definition", "--json"])
        assert result.exit_code == 0, result.output
        assert fake_client.workflows.list_kwargs["include_definition"] is True


class TestWorkflowListDateFilters:
    def test_last_run_window_is_parsed_and_forwarded(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(
            [
                "workflows",
                "list",
                "--last-run-after",
                "2025-01-01T00:00:00Z",
                "--last-run-before",
                "2025-02-01T00:00:00Z",
                "--json",
            ]
        )

        assert result.exit_code == 0, result.output
        assert fake_client.workflows.list_kwargs["last_run_after"] == dt.datetime(2025, 1, 1, tzinfo=dt.timezone.utc)
        assert fake_client.workflows.list_kwargs["last_run_before"] == dt.datetime(2025, 2, 1, tzinfo=dt.timezone.utc)

    def test_unparseable_datetime_is_an_error(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "list", "--last-run-after", "last tuesday", "--json"])

        assert result.exit_code == 1
        assert "INVALID_DATETIME" in result.output


class TestWorkflowUploadsPaging:
    def test_limit_and_offset_are_forwarded(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["--no-color", "workflows", "uploads", "wf-1", "--limit", "10", "--offset", "20"])

        assert result.exit_code == 0, result.output
        assert fake_client.workflows.uploads_kwargs == {"workflow_id": "wf-1", "limit": 10, "offset": 20}

    def test_partial_page_says_nothing(self, fake_client: FakeClient, tmp_home) -> None:
        """Fewer rows than --limit is the whole result set; there is nothing to warn about."""
        fake_client.workflows.upload_count = 3
        result = _invoke(["--no-color", "workflows", "uploads", "wf-1", "--limit", "10"])

        assert result.exit_code == 0, result.output
        assert "Showing" not in result.output

    def test_full_page_warns_that_there_may_be_more(self, fake_client: FakeClient, tmp_home) -> None:
        """``ApiListResponseUploadOut`` carries no ``pagination.total``, so an exact-fit page is
        indistinguishable from the end of the list — and silence there reads as completeness."""
        fake_client.workflows.upload_count = 10
        result = _invoke(["--no-color", "workflows", "uploads", "wf-1", "--limit", "10"])

        assert result.exit_code == 0, result.output
        assert "Showing 10 rows — a full page, so there may be more." in result.output
        assert "--offset" in result.output


class TestRunDataIncludeDropped:
    def test_omitted_by_default(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "runs", "data", "wf-1", "run-1", "--json"])

        assert result.exit_code == 0, result.output
        assert "include_dropped" not in fake_client.workflows.run_data_kwargs

    def test_forwarded_when_asked(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workflows", "runs", "data", "wf-1", "run-1", "--include-dropped", "--json"])

        assert result.exit_code == 0, result.output
        assert fake_client.workflows.run_data_kwargs["include_dropped"] is True


class TestWorkspaceRoutingSettings:
    def test_float_and_tristate_bool_are_forwarded(self, fake_client: FakeClient, tmp_home) -> None:
        result = _invoke(["workspace", "update", "ws-1", "--routing-price-sensitivity", "0.25", "--no-routing-llm-fit"])

        assert result.exit_code == 0, result.output
        assert fake_client.workspaces.update_kwargs == {
            "workspace_id": "ws-1",
            "routing_price_sensitivity": 0.25,
            "routing_llm_fit": False,
        }

    def test_untouched_settings_are_not_sent(self, fake_client: FakeClient, tmp_home) -> None:
        """A partial patch must not restate fields the user did not name."""
        result = _invoke(["workspace", "update", "ws-1", "--name", "Renamed"])

        assert result.exit_code == 0, result.output
        assert fake_client.workspaces.update_kwargs == {"workspace_id": "ws-1", "name": "Renamed"}

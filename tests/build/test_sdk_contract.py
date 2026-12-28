"""Contract test: the CLI surface and the real Fern SDK must agree, in both directions.

Auto-derived from :data:`onepin._cli._spec.TABLE`. For each command this asserts that:

- the dotted ``method`` path resolves to a callable on a built client,
- each positional arg and each forwarded option ``dest`` is a parameter the method accepts
  (or the method accepts ``**kwargs``),
- each positional arg reaches the parameter of its own name the way the dispatcher sends it
  (positionally, or by keyword where the method takes it keyword-only),
- every parameter the method marks *required* is supplied by the row (positional, option,
  or const), and
- every parameter the method *accepts* is either reachable from the CLI or listed in
  :data:`_INTENTIONALLY_UNEXPOSED` with a reason, and
- every method the generated client *has* is a CLI command or listed in
  :data:`_INTENTIONALLY_UNCOVERED` with a reason.

The first four are the CLI -> SDK direction: they fail loudly if a Fern regen renames or
drops a method/param the CLI depends on.

The last two are SDK -> CLI, and it is the direction that actually goes wrong here. The
BE -> SDK half of the pipeline is automatic, so a new query parameter lands in
``src/onepin/<resource>/client.py`` on the next regen with nobody in the loop; the SDK -> CLI
half is hand-written, so it lands nowhere. Nothing was red while ``GET /voices`` grew
``age``/``category``/``accent`` and ``voices list`` kept offering four of its eight filters
for months -- the discovery path was a user saying the agent behaved oddly, not a test. Since
``ci.yml`` runs the whole suite on every PR, including the regen PRs, asserting the reverse
direction here turns that silence into a failing check on the regen PR itself.

That last sentence is load-bearing and was false for a while: ``tests/build`` is only reachable
because ``pyproject.toml`` drops ``build`` from pytest's default ``norecursedirs``. See
``tests/unit/test_collection.py``.

Both directions are then repeated for the hand-written composites, which are not TABLE rows and
which every parametrized check above therefore skips. See :data:`_COMPOSITE_CALLS`.
"""

from __future__ import annotations

import inspect
import re
from pathlib import Path
from typing import get_args

import pytest

from onepin._cli._dispatch import _accepts_workspace_kwarg, _resolve_method, _route_args
from onepin._cli._spec import TABLE, Cmd
from onepin.client import OnePinClient
from onepin.types import NodeType

# Options whose dest is consumed by the CLI itself, not forwarded to the SDK.
_LOCAL_DESTS = {"json_output_local", "reveal", "yes"}
_LOCAL_FLAGS = {"--json", "--reveal", "--yes"}

# Never a CLI flag on any command: `self` is the bound receiver and `request_options` is the
# SDK's per-call transport knob (retries, timeout, extra headers), which the CLI configures
# from the environment rather than per invocation.
_NEVER_A_FLAG = {"self", "request_options"}

# SDK params a command deliberately does not expose, keyed by command path, valued by reason.
#
# This exists to keep "we decided not to" distinguishable from "nobody noticed". Those two
# look identical in a command table -- which is exactly how the voice filters sat unexposed --
# so an entry here is a decision written down, and `test_allowlist_has_no_stale_entries`
# deletes it the moment it stops being true.
_RAN_BY = "Deprecated alias of `touched_by` (same filter, scheduled for removal); --touched-by covers it."

_INTENTIONALLY_UNEXPOSED: dict[tuple[str, ...], dict[str, str]] = {
    ("workflows", "list"): {"ran_by": _RAN_BY},
    ("workflows", "facets"): {"ran_by": _RAN_BY},
}

# SDK methods with no CLI command, keyed by dotted path, valued by reason. Same contract as
# _INTENTIONALLY_UNEXPOSED, one level up: a new endpoint lands in the generated client on the next
# regen with nobody in the loop, and before this list existed it reached no command and failed no
# test -- the whole pronunciation dictionary sat unreachable from the CLI that way.
_INTENTIONALLY_UNCOVERED: dict[str, str] = {
    "auth.whoami": "Reached by `onepin login` / `onepin whoami` through raw httpx (`_http._call_whoami`), so "
    "authentication works before an SDK client can be built.",
    "nodes.get_node_detail": "`nodes show` calls the v2 node detail; v1 rejects API-key auth (see that TABLE row).",
    "dictionary.read_pronunciations": "Reads a letter fragment selected while typing in the web editor's IPA field; "
    "`dictionary suggest` is the whole-word question a terminal asks.",
    "uploads.put_upload_content": "A second transport for the byte upload `uploads create` already performs through "
    "the presigned URL.",
    "workflows.check_workflow_name_availability": "Deprecated shim kept for the pre-auto-name web client.",
    "workflows.estimate_workflow": "Documented as equivalent to `POST /runs/preview`, which `workflows preview-run` "
    "calls; the API says to prefer that path.",
    "workflows.update_workflow": "Full replace (PUT). `workflows update` (PATCH) sets the same fields without "
    "wiping the ones a caller leaves out.",
    "workspaces.create_workspace_org_checkout": "Creates a Stripe Checkout page for card entry, which needs a browser "
    "and a return URL.",
}


def _resolve_cmd_method(cmd: Cmd):
    client = OnePinClient(token="op_live_test")
    return _resolve_method(client, cmd.method_paths)


def _node_type_option():
    cmd = next(cmd for cmd in TABLE if cmd.path == ("workflows", "runs", "steps"))
    return next(option for option in cmd.options if option.flag == "--node-type")


def test_run_steps_node_type_choices_match_public_type() -> None:
    """The --node-type choices must stay equal to the generated NodeType.

    This passes by construction while `_spec._NODE_TYPES` derives from `NodeType`; it exists to
    fail if someone re-hardcodes the tuple, which is what previously made every regen that added
    a node type break the build.
    """
    public_values = tuple(
        value for branch in get_args(NodeType) for value in get_args(branch) if isinstance(value, str)
    )

    assert _node_type_option().type == public_values


def test_node_type_choices_are_not_empty() -> None:
    """Guard the derivation itself.

    Deriving from `NodeType` is only safe while `get_args` actually yields the literals. If a
    future Fern release emits `NodeType` in another shape, the comprehension would quietly
    produce `()` and `--node-type` would accept nothing — equal to the (also empty) expectation
    above, so the test there could not catch it. Anchor on literals the API is not going to drop.
    """
    choices = _node_type_option().type

    assert isinstance(choices, tuple)
    assert {"source_script", "operator_generator"} <= set(choices), (
        f"NodeType derivation yielded {choices!r} — the generated NodeType shape likely changed"
    )


def _literal_values(alias) -> tuple[str, ...]:
    return tuple(value for branch in get_args(alias) for value in get_args(branch) if isinstance(value, str))


def test_workflow_uploads_category_choices_match_endpoint_type() -> None:
    """`workflows uploads --category` borrows the upload enum; it must equal the endpoint's own.

    The endpoint's alias lives under `onepin.workflows`, which the CLI may not import at startup,
    so the choices come from `UploadRequestCategory` instead. That is only correct while the two
    agree, and nothing else would notice the day they stop.
    """
    from onepin.workflows.types import ListWorkflowUploadsApiV1WorkflowsWorkflowIdUploadsGetRequestCategory

    cmd = next(cmd for cmd in TABLE if cmd.path == ("workflows", "uploads"))
    option = next(option for option in cmd.options if option.flag == "--category")

    assert set(option.type) == set(
        _literal_values(ListWorkflowUploadsApiV1WorkflowsWorkflowIdUploadsGetRequestCategory)
    )


def test_composite_choice_enums_match_generated_types() -> None:
    """The composites' hand-listed Choice enums must equal the generated aliases they stand in for."""
    from onepin._cli.commands.composites import DictionaryMode, DownloadFormat
    from onepin.types import RunDictionarySelectionInMode
    from onepin.workflows.types import DownloadRunApiV1WorkflowsWorkflowIdRunsRunIdDownloadGetRequestFormat

    download_formats = _literal_values(DownloadRunApiV1WorkflowsWorkflowIdRunsRunIdDownloadGetRequestFormat)
    assert {member.value for member in DownloadFormat} == set(download_formats)
    assert {member.value for member in DictionaryMode} == set(_literal_values(RunDictionarySelectionInMode))


@pytest.mark.parametrize("cmd", TABLE, ids=lambda c: ".".join(c.path))
def test_method_resolves(cmd: Cmd) -> None:
    method = _resolve_cmd_method(cmd)
    assert callable(method), f"{cmd.method} is not callable"


@pytest.mark.parametrize("cmd", TABLE, ids=lambda c: ".".join(c.path))
def test_declared_params_subset_of_signature(cmd: Cmd) -> None:
    method = _resolve_cmd_method(cmd)
    sig = inspect.signature(method)
    params = sig.parameters
    accepts_kwargs = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

    declared = [dest for dest, _ in cmd.args]
    for opt in cmd.options:
        flag = opt.flag.split()[0]
        if opt.dest_name in _LOCAL_DESTS or flag in _LOCAL_FLAGS:
            continue
        # A `query_fallback` option is declared against the *spec*, not against this SDK
        # snapshot: it exists because the parameter shipped server-side and this repo has not
        # regenerated yet. The dispatcher routes it through
        # request_options.additional_query_parameters exactly while it is missing here, so
        # "the method does not accept it" is the expected state, not the drift this asserts.
        # `test_query_fallback_is_still_needed` is the check that ends that state.
        if opt.query_fallback:
            continue
        declared.append(opt.dest_name)
    declared.extend(cmd.consts.keys())

    if accepts_kwargs:
        return
    for name in declared:
        assert name in params, f"{cmd.method} does not accept declared param {name!r} (have {list(params)})"


def _query_fallback_opts() -> list[tuple[Cmd, str]]:
    return [(cmd, opt.dest_name) for cmd in TABLE for opt in cmd.options if opt.query_fallback]


@pytest.mark.parametrize(
    ("cmd", "dest"), _query_fallback_opts(), ids=lambda value: value if isinstance(value, str) else ".".join(value.path)
)
def test_query_fallback_is_still_needed(cmd: Cmd, dest: str) -> None:
    """A `query_fallback` bridge must disappear the moment the SDK grows the real keyword.

    The bridge is a workaround for one window -- the parameter is live on the API, and the
    generated client has not caught up. Left in place past that window it is a second, dimmer
    code path for something the SDK now does natively, and the kind of thing that is only
    found when it breaks. Failing here on the regen PR that closes the gap is what makes it
    get deleted then, rather than becoming permanent.
    """
    params = inspect.signature(_resolve_cmd_method(cmd)).parameters

    assert dest not in params, (
        f"{'.'.join(cmd.path)}: {cmd.method} now accepts {dest!r} natively, so the "
        f"query_fallback=True bridge on that Opt is dead code — drop it from _spec.py."
    )


@pytest.mark.parametrize("cmd", TABLE, ids=lambda c: ".".join(c.path))
def test_required_params_supplied(cmd: Cmd) -> None:
    method = _resolve_cmd_method(cmd)
    sig = inspect.signature(method)

    supplied = {dest for dest, _ in cmd.args}
    supplied |= set(cmd.consts.keys())
    for opt in cmd.options:
        flag = opt.flag.split()[0]
        if opt.dest_name in _LOCAL_DESTS or flag in _LOCAL_FLAGS:
            continue
        supplied.add(opt.dest_name)
    # The dispatcher conditionally forwards workspace_id from the root flag.
    supplied.add("workspace_id")

    for name, param in sig.parameters.items():
        if name in ("self", "request_options"):
            continue
        if param.kind in (inspect.Parameter.VAR_KEYWORD, inspect.Parameter.VAR_POSITIONAL):
            continue
        required = param.default is inspect.Parameter.empty
        if required:
            assert name in supplied, f"{cmd.method} requires {name!r} but the TABLE row does not supply it"


@pytest.mark.parametrize("cmd", [cmd for cmd in TABLE if cmd.args], ids=lambda c: ".".join(c.path))
def test_args_bind_to_their_own_params(cmd: Cmd) -> None:
    """Each positional CLI arg must reach the SDK param of the same name, the way the dispatcher sends it.

    The checks above compare names only, and a name match says nothing about how the value is
    passed: a keyword-only param sent positionally is a ``TypeError`` on every call, and two path
    params declared out of order swap silently.
    """
    method = _resolve_cmd_method(cmd)
    values = [f"<{dest}>" for dest, _ in cmd.args]
    kwargs: dict[str, object] = {}
    positional = _route_args(method, cmd, list(values), kwargs)

    bound = inspect.signature(method).bind_partial(*positional, **kwargs)

    for (dest, _), value in zip(cmd.args, values):
        assert bound.arguments.get(dest) == value, f"{cmd.method}: the {dest!r} arg does not reach the {dest!r} param"


def _exposed_dests(cmd: Cmd) -> set[str]:
    """Every SDK keyword a user can reach from this command's flags, args and consts."""
    exposed = {dest for dest, _ in cmd.args} | set(cmd.consts)
    for opt in cmd.options:
        if opt.dest_name in _LOCAL_DESTS or opt.flag.split()[0] in _LOCAL_FLAGS:
            continue
        exposed.add(opt.dest_name)
    return exposed


def _accepted_params(method) -> set[str]:
    """Every param of ``method`` a CLI flag could plausibly fill.

    ``workspace_id`` is excluded when the method takes it *keyword-only*, which is the SDK's
    workspace-scoping convention: the dispatcher fills that from the global ``--workspace`` /
    ``ONEPIN_WORKSPACE_ID``, so it is reachable without a per-command flag. A method whose
    ``workspace_id`` is positional is a path parameter instead and gets no such pass.
    """
    sig = inspect.signature(method)
    accepted = {
        name
        for name, param in sig.parameters.items()
        if param.kind not in (inspect.Parameter.VAR_KEYWORD, inspect.Parameter.VAR_POSITIONAL)
    } - _NEVER_A_FLAG
    if _accepts_workspace_kwarg(method):
        accepted.discard("workspace_id")
    return accepted


def _unexposed_params(cmd: Cmd) -> set[str]:
    """SDK params this command accepts but offers no way to set."""
    return _accepted_params(_resolve_cmd_method(cmd)) - _exposed_dests(cmd)


@pytest.mark.parametrize("cmd", TABLE, ids=lambda c: ".".join(c.path))
def test_no_unexposed_sdk_params(cmd: Cmd) -> None:
    """Every param the SDK accepts is reachable from the CLI, or allowlisted with a reason.

    This is the drift check the regen PR runs: the generated client gains a param, no
    hand-written flag gains with it, and this goes red naming the command and the param
    instead of leaving the gap to be found in use months later.
    """
    missing = _unexposed_params(cmd) - set(_INTENTIONALLY_UNEXPOSED.get(cmd.path, {}))

    assert not missing, (
        f"{'.'.join(cmd.path)}: {cmd.method} accepts {sorted(missing)} but the CLI has no flag "
        f"for it. Either add an Opt(...) to the row in _spec.py, or record the decision in "
        f"_INTENTIONALLY_UNEXPOSED with the reason."
    )


def test_allowlist_has_no_stale_entries() -> None:
    """The allowlist may only name gaps that are still gaps.

    An allowlist nobody prunes is worse than none: it silently keeps excusing a param that
    has since been exposed, or one the API dropped. Both mean the recorded reason no longer
    describes the code, so both fail here.
    """
    by_path = {cmd.path: cmd for cmd in TABLE}

    for path, reasons in _INTENTIONALLY_UNEXPOSED.items():
        cmd = by_path.get(path)
        assert cmd is not None, f"_INTENTIONALLY_UNEXPOSED names {path}, which is not a command in TABLE"
        assert reasons, f"{'.'.join(path)}: allowlist entry is empty — drop the key instead"
        stale = set(reasons) - _unexposed_params(cmd)
        assert not stale, (
            f"{'.'.join(path)}: allowlist still excuses {sorted(stale)}, which the CLI now exposes "
            f"or the SDK no longer accepts — delete those entries"
        )
        for param, reason in reasons.items():
            assert reason.strip(), f"{'.'.join(path)}.{param}: allowlisted with no reason"


# === hand-written composites =============================================================
#
# The checks above are parametrized over TABLE, so they see only the spec-driven commands.
# The composites in `onepin._cli.commands.composites` call the SDK directly and are invisible
# to every one of them -- including `workflows duplicate` and `workflows preview-run`, which
# were TABLE rows until they grew flags the table cannot express. Not every composite has a
# test that goes through the real client, so without the checks below a regen that renames
# `duplicate_workflow` can leave the generated PR green and surface as an AttributeError in a
# user's terminal.
#
# Keyed by dotted SDK path, valued by the params the composite actually passes.
_COMPOSITE_CALLS: dict[str, frozenset[str]] = {
    "dictionary.bulk_create_dictionary_entries": frozenset({"entries", "workspace_id"}),
    "uploads.create": frozenset({"filename", "category", "workspace_id"}),
    "voices.find_voices_similar_to_audio": frozenset({"request", "limit", "language"}),
    "voices.get": frozenset({"voice_id", "workspace_id"}),
    "voices.measure_audio_pace": frozenset({"request"}),
    "voices.preview": frozenset({"voice_id", "language", "model", "workspace_id"}),
    "workflows.download_run": frozenset({"workflow_id", "run_id", "workspace_id", "format"}),
    "workflows.download_run_node": frozenset({"workflow_id", "run_id", "node_id", "workspace_id"}),
    "workflows.duplicate_workflow": frozenset({"workflow_id", "workspace_id"}),
    "workflows.get": frozenset({"workflow_id", "workspace_id"}),
    "workflows.patch_workflow": frozenset({"workflow_id", "workspace_id", "name", "definition"}),
    "workflows.preview_run": frozenset({"workflow_id", "workspace_id", "script_text", "source_language", "dictionary"}),
    "workflows.runs.start": frozenset(
        {"workflow_id", "workspace_id", "script_text", "source_language", "dictionary", "max_outcome_rates"}
    ),
    "workflows.runs.status": frozenset({"workflow_id", "run_id", "workspace_id"}),
}

# Same contract as _INTENTIONALLY_UNEXPOSED, keyed by dotted SDK path.
_COMPOSITE_UNEXPOSED: dict[str, dict[str, str]] = {
    "workflows.preview_run": {
        "max_outcome_rates": "The API documents it as ignored by the preview routes: it is a ceiling on what a "
        "started run may be charged, and a preview starts nothing. `workflows run --max-outcome-rates` reaches it.",
    },
}


def _resolve_composite_method(dotted: str):
    return _resolve_method(OnePinClient(token="op_live_test"), dotted)


def _cli_reachable(dotted: str) -> set[str]:
    """Params of one SDK method reachable from anywhere in the CLI.

    A method can be shared: ``workflows.patch_workflow`` backs both the ``workflows update``
    TABLE row and two composites, so ``description`` is reachable even though no composite
    passes it. The union is the question the drift check actually asks -- "can a user set
    this at all" -- not "does this one call site set it".
    """
    reachable = set(_COMPOSITE_CALLS.get(dotted, frozenset()))
    for cmd in TABLE:
        paths = cmd.method_paths if isinstance(cmd.method_paths, tuple) else (cmd.method_paths,)
        if dotted in paths:
            reachable |= _exposed_dests(cmd)
    return reachable


@pytest.mark.parametrize("dotted", sorted(_COMPOSITE_CALLS), ids=lambda d: d)
def test_composite_method_resolves(dotted: str) -> None:
    """Every SDK method a composite calls still exists on a built client.

    This is `test_method_resolves` for the commands that are not TABLE rows. A rename in a
    regen fails here instead of at the moment a user runs the command.
    """
    assert callable(_resolve_composite_method(dotted)), f"{dotted} resolved to something not callable"


@pytest.mark.parametrize("dotted", sorted(_COMPOSITE_CALLS), ids=lambda d: d)
def test_composite_passed_params_are_accepted(dotted: str) -> None:
    """Every param a composite passes is one the SDK method still takes."""
    accepted = set(inspect.signature(_resolve_composite_method(dotted)).parameters)
    unknown = _COMPOSITE_CALLS[dotted] - accepted
    assert not unknown, (
        f"{dotted}: composites.py passes {sorted(unknown)}, which the method no longer accepts — "
        f"update the call site in composites.py and the entry in _COMPOSITE_CALLS"
    )


@pytest.mark.parametrize("dotted", sorted(_COMPOSITE_CALLS), ids=lambda d: d)
def test_no_unexposed_composite_sdk_params(dotted: str) -> None:
    """Reverse drift for the composites: a param the SDK gains must reach the CLI or be excused."""
    missing = _accepted_params(_resolve_composite_method(dotted)) - _cli_reachable(dotted)
    missing -= set(_COMPOSITE_UNEXPOSED.get(dotted, {}))

    assert not missing, (
        f"{dotted}: accepts {sorted(missing)} but no CLI flag reaches it. Either add the option "
        f"to the composite in commands/composites.py (and to _COMPOSITE_CALLS), or record the "
        f"decision in _COMPOSITE_UNEXPOSED with the reason."
    )


def test_composite_allowlist_has_no_stale_entries() -> None:
    """The composite allowlist may only name gaps that are still gaps."""
    for dotted, reasons in _COMPOSITE_UNEXPOSED.items():
        assert dotted in _COMPOSITE_CALLS, f"_COMPOSITE_UNEXPOSED names {dotted}, which is not in _COMPOSITE_CALLS"
        assert reasons, f"{dotted}: allowlist entry is empty — drop the key instead"
        gaps = _accepted_params(_resolve_composite_method(dotted)) - _cli_reachable(dotted)
        stale = set(reasons) - gaps
        assert not stale, (
            f"{dotted}: allowlist still excuses {sorted(stale)}, which the CLI now reaches or the "
            f"SDK no longer accepts — delete those entries"
        )
        for param, reason in reasons.items():
            assert reason.strip(), f"{dotted}.{param}: allowlisted with no reason"


def test_composite_calls_covers_every_sdk_call_site() -> None:
    """_COMPOSITE_CALLS must name every SDK method composites.py actually calls.

    A hand-maintained list silently stops covering the code it was written for. Reading the
    call sites out of the source keeps a newly added composite from slipping past the three
    checks above the same way `duplicate`/`preview-run` slipped past the TABLE ones.
    """
    import onepin._cli.commands.composites as composites_module

    source = Path(composites_module.__file__).read_text(encoding="utf-8")
    # `client.workflows.runs.start(` / `client.voices.get(`, and the bare-attribute form
    # `method = client.workflows.download_run` used where the method is picked then called.
    called = {match.group(1) for match in re.finditer(r"\bclient\.((?:[a-z_]+\.)+[a-z_]+)\b", source)}
    called = {path for path in called if not path.startswith("_")}

    missing = called - set(_COMPOSITE_CALLS)
    assert not missing, (
        f"composites.py calls {sorted(missing)} but _COMPOSITE_CALLS does not list it — add an "
        f"entry so the drift checks cover the new call site"
    )

    unused = set(_COMPOSITE_CALLS) - called
    assert not unused, f"_COMPOSITE_CALLS lists {sorted(unused)}, which composites.py no longer calls — drop it"


# === every SDK method reaches the CLI ====================================================


def _sdk_methods() -> set[str]:
    """Every public method on a built client, as dotted paths (``workflows.runs.start``).

    Walked from the live object rather than parsed from source, so it sees exactly what a
    caller can call: sub-clients are followed, ``with_raw_response`` and private helpers are not.
    """
    found: set[str] = set()

    def walk(obj: object, prefix: str) -> None:
        for name in dir(obj):
            if name.startswith("_") or name == "with_raw_response":
                continue
            attr = getattr(obj, name)
            if inspect.ismethod(attr):
                found.add(prefix + name)
            elif type(attr).__module__.startswith("onepin.") and type(attr).__name__.endswith("Client"):
                walk(attr, f"{prefix}{name}.")

    walk(OnePinClient(token="op_live_test"), "")
    return found


def _cli_methods() -> set[str]:
    return {path for cmd in TABLE for path in cmd.method_paths} | set(_COMPOSITE_CALLS)


def test_sdk_method_discovery_finds_the_client() -> None:
    """Guard the walk itself: an empty discovery would make the check below pass by vacuity."""
    methods = _sdk_methods()

    assert len(methods) >= 80, f"only {len(methods)} SDK methods discovered — the client shape likely changed"
    assert {"workflows.runs.start", "voices.list"} <= methods


def test_every_sdk_method_reaches_the_cli() -> None:
    """A method the SDK gains must become a command, or be excused with a reason.

    This is what makes a brand-new endpoint fail the regen PR. The parameter checks above only
    look at methods a command already calls, so a new endpoint passed all of them untouched.
    """
    missing = _sdk_methods() - _cli_methods() - set(_INTENTIONALLY_UNCOVERED)

    assert not missing, (
        f"{sorted(missing)} have no CLI command. Add a Cmd row to _spec.py (or a composite in "
        f"commands/composites.py plus its _COMPOSITE_CALLS entry), or record the decision in "
        f"_INTENTIONALLY_UNCOVERED with the reason."
    )


def test_uncovered_allowlist_has_no_stale_entries() -> None:
    methods = _sdk_methods()
    covered = _cli_methods()

    for dotted, reason in _INTENTIONALLY_UNCOVERED.items():
        assert dotted in methods, f"_INTENTIONALLY_UNCOVERED names {dotted}, which the SDK no longer has — drop it"
        assert dotted not in covered, f"_INTENTIONALLY_UNCOVERED excuses {dotted}, which a command now calls — drop it"
        assert reason.strip(), f"{dotted}: allowlisted with no reason"


# === generated reference.md vs the generated clients =====================================
#
# reference.md is written by the same generator, in the same run, from the same spec as the
# code it documents, so the two cannot disagree without one of them being wrong. They do: the
# "⚙️ Parameters" table is built from a pre-transform view of the method while the code — and
# the "🔌 Usage" snippet in the same section — use the post-transform one. A reader who follows
# the table gets a TypeError before a request is ever sent.
#
# Parametrizing over every documented method, rather than naming the few known-bad ones, is
# the difference between catching this class of defect and catching one instance of it.

_REFERENCE = Path(__file__).parents[2] / "src" / "onepin" / "reference.md"
_PARAMS_HEADING = "#### ⚙️ Parameters"
_SECTION_RE = re.compile(r"<details><summary><code>client\.([\w.]*?)(?:<a [^>]+>)?(\w+)</a>\(")
_PARAM_RE = re.compile(r"\*\*(\w+):\*\*")


def _reference_sections() -> list[tuple[str, tuple[str, ...]]]:
    """Every documented method as (dotted SDK path, the params its table lists)."""
    text = _REFERENCE.read_text(encoding="utf-8")
    sections = []
    for match in _SECTION_RE.finditer(text):
        owner, name = match.group(1).rstrip("."), match.group(2)
        body = text[match.start() : text.index("</details>", match.start())]
        # Only the parameter table. Descriptions use `**Bold:**` for their own subheadings
        # (`**Pagination:**`, `**Deprecated:**`), which are prose, not parameters.
        heading = body.find(_PARAMS_HEADING)
        documented = tuple(_PARAM_RE.findall(body[heading:])) if heading >= 0 else ()
        sections.append((f"{owner}.{name}" if owner else name, documented))
    return sections


_REFERENCE_SECTIONS = _reference_sections()

_INLINED_BODY = (
    "Generator documents the pre-inlining wrapper model while generating a method that takes "
    "the body's fields as flattened kwargs — no generated method accepts `request` at all."
)
_RESERVED_WORD = (
    "Generator documents the wire name while generating `from_`, because `from` is a Python "
    "keyword — the documented call is not even syntactically valid."
)

# Documented-vs-generated mismatches, keyed by dotted SDK path, valued by param -> reason.
#
# Same contract as _INTENTIONALLY_UNEXPOSED, and recorded here rather than fixed in place for a
# reason beyond taste: reference.md is regenerated on every regen and is not in `.fernignore`,
# so a local correction survives exactly until the next PR. The fix belongs in the generator —
# which `fern/generators.yml` pins to `latest`, so this list doubles as the record of what the
# current unpinned generator gets wrong.
_RUN_BODY_FIELDS = ("request", "script_text", "source_language", "dictionary", "max_outcome_rates")

_REFERENCE_DEFECTS: dict[str, dict[str, str]] = {
    "dictionary.create_dictionary_entry": dict.fromkeys(
        ("request", "word", "locale", "ipa", "type", "description"), _INLINED_BODY
    ),
    "workflows.estimate_workflow": dict.fromkeys(_RUN_BODY_FIELDS, _INLINED_BODY),
    "workflows.preview_run": dict.fromkeys(_RUN_BODY_FIELDS, _INLINED_BODY),
    "workflows.runs.start": dict.fromkeys(_RUN_BODY_FIELDS, _INLINED_BODY),
    "workspace_members.update_member_role": dict.fromkeys(("request", "role"), _INLINED_BODY),
    "workspace_members.update_invite_role": dict.fromkeys(("request", "role"), _INLINED_BODY),
    "workflows.runs_summary": dict.fromkeys(("from", "from_"), _RESERVED_WORD),
}


def _reference_mismatch(dotted: str, documented: tuple[str, ...]) -> tuple[set[str], set[str]]:
    """(params the table invents, params the table omits) for one documented method."""
    accepted = set(inspect.signature(_resolve_method(OnePinClient(token="op_live_test"), dotted)).parameters)
    accepted.discard("self")
    return set(documented) - accepted, accepted - set(documented)


@pytest.mark.parametrize(
    ("dotted", "documented"),
    _REFERENCE_SECTIONS,
    ids=[dotted for dotted, _ in _REFERENCE_SECTIONS],
)
def test_reference_params_match_signature(dotted: str, documented: tuple[str, ...]) -> None:
    """Each parameter table must name exactly the params its method takes.

    Both directions are drift, but they are not equally bad: a param the table invents is a
    documented call that raises, while one it omits is a capability users cannot discover.
    """
    invented, omitted = _reference_mismatch(dotted, documented)
    excused = set(_REFERENCE_DEFECTS.get(dotted, {}))

    assert not invented - excused, (
        f"{dotted}: reference.md documents {sorted(invented - excused)}, which the method does not "
        f"accept — following the docs raises TypeError. Fix the generator (reference.md is "
        f"regenerated, so editing it here is lost), or record it in _REFERENCE_DEFECTS."
    )
    assert not omitted - excused, (
        f"{dotted}: the method accepts {sorted(omitted - excused)} but reference.md's parameter "
        f"table omits it. Same two options as above."
    )


def test_reference_sections_are_discoverable() -> None:
    """Guard the parse itself.

    The check above is parametrized over whatever `_reference_sections` finds, so a generator
    that reshapes the surrounding markup would empty the parametrization and leave the suite
    green by vacuity — the exact silence this file exists to end. Anchor on the shape instead.
    """
    sections = dict(_REFERENCE_SECTIONS)

    assert len(sections) >= 80, f"only {len(sections)} methods parsed out of reference.md — markup likely changed"
    assert "workflows.runs.start" in sections, "reference.md parse no longer finds a known method path"
    tableless = sorted(dotted for dotted, params in sections.items() if not params)
    assert not tableless, f"{tableless} parsed with no parameters — the {_PARAMS_HEADING!r} heading likely moved"


def test_reference_defect_allowlist_has_no_stale_entries() -> None:
    """The allowlist may only name mismatches that are still mismatches.

    This is what fails on the regen that fixes the generator: the defect is gone, the excuse is
    not, and the excuse has to go with it.
    """
    documented_by_path = dict(_REFERENCE_SECTIONS)

    for dotted, reasons in _REFERENCE_DEFECTS.items():
        assert dotted in documented_by_path, f"_REFERENCE_DEFECTS names {dotted}, which reference.md does not document"
        assert reasons, f"{dotted}: allowlist entry is empty — drop the key instead"
        invented, omitted = _reference_mismatch(dotted, documented_by_path[dotted])
        stale = set(reasons) - (invented | omitted)
        assert not stale, (
            f"{dotted}: allowlist still excuses {sorted(stale)}, which reference.md and the client "
            f"now agree on — delete those entries"
        )
        for param, reason in reasons.items():
            assert reason.strip(), f"{dotted}.{param}: allowlisted with no reason"

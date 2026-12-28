"""Declarative command table: every table-driven CLI command described as data.

The CLI surface is ~55 near-identical commands over the Fern SDK. Rather than write a
function per command, each is a :class:`Cmd` row here and the dispatcher
(:mod:`onepin._cli._dispatch`) synthesizes a native Typer command from it. Hand-written
composites (``workflows run --watch``, ``uploads create``, downloads, schemas) live in
``commands/*`` and are wired separately.

Transforms, types, and unwrap modes are intentionally explicit strings/enums so the table
stays readable and the dispatcher stays a small interpreter.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional, get_args

from onepin.types import (
    NodeType,
    TemplateCategory,
    VoiceAccent,
    VoiceAge,
    VoiceCategory,
    VoiceControl,
    VoiceEnergy,
    VoiceGender,
    VoicePaceBand,
)
from onepin.dictionary.types import (
    ListDictionaryEntriesApiV1DictionaryGetRequestOrder,
    ListDictionaryEntriesApiV1DictionaryGetRequestSort,
    SearchDictionaryEntriesApiV1DictionarySearchGetRequestOrder,
    SearchDictionaryEntriesApiV1DictionarySearchGetRequestSort,
)
from onepin.uploads.types import UploadRequestCategory
from onepin.users.types import ListMyTemplatesApiV1UsersMeTemplatesGetRequestSort
from onepin.voices.types import (
    ListVoicesRequestOrderItem,
    ListVoicesRequestSortItem,
    ListVoicesRequestSourceItem,
)


@dataclass(frozen=True)
class Opt:
    """A single optional flag on a command.

    Attributes:
        flag: The CLI flag, e.g. ``--status`` (extra aliases space-separated, e.g. ``-l --limit``).
            A boolean may declare its off-switch with a slash (``--x/--no-x``), which makes it
            tri-state: on, off, or absent.
        type: One of ``"str"``, ``"int"``, ``"float"``, ``"bool"``, ``"datetime"``, or a tuple of
            literal choices ``("a", "b", ...)`` which renders as a Typer Choice.
        default: Default value passed to ``typer.Option``. A ``"bool"`` defaulting to ``False`` is
            a switch the SDK only ever sees as ``True`` (the dispatcher drops it at its default);
            one defaulting to ``None`` is tri-state and forwards an explicit ``False`` too, which
            is what an SDK param whose ``False`` means something (a filter, a stored setting)
            needs. Pair that default with a ``--x/--no-x`` flag so the off side is reachable.
        dest: SDK keyword the value is forwarded as (defaults to the flag name de-dashed).
        transform: Optional value transform applied before forwarding. One of
            ``"wrap_list"``, ``"comma_list"``, ``"datetime"``, ``"provider_key_request"``, ``"json_file"``,
            ``"text_file"`` (inline text or ``@path``).
        help: Help text shown in ``--help`` and the JSON manifest.
        required: Whether Typer should require the flag.
        multiple: Whether the flag may be repeated (``list`` of values).
        requires: Other flags on the same command that must also be set for this one to mean
            anything. Checked before the request goes out, so a precondition the server states
            (and answers with a 422) costs a usage error instead of a round trip.
        requires_note: Why that precondition exists, appended to the usage error. A caller who is
            told only *that* a combination is refused has to guess whether to add the other flag
            or drop this one; the reason is what makes that obvious.
        query_fallback: Forward the value as a raw query parameter when the generated SDK method
            has no such keyword *yet*. This is the bridge for a spec parameter that has shipped
            server-side but has not reached this repo through a Fern regen: the dispatcher uses
            the native keyword the moment the regen adds it, so nothing here has to change back.
            Never a way to reach a parameter the API does not have --
            ``tests/build/test_sdk_contract.py`` deletes the flag once the SDK catches up.
    """

    flag: str
    type: Any = "str"
    default: Any = None
    dest: Optional[str] = None
    transform: Optional[str] = None
    help: str = ""
    required: bool = False
    multiple: bool = False
    requires: tuple[str, ...] = ()
    requires_note: str = ""
    query_fallback: bool = False

    @property
    def dest_name(self) -> str:
        """The SDK keyword this option forwards as.

        Derived from the first flag, minus any ``/--no-x`` off-switch: ``--has-failed-run/
        --no-has-failed-run`` forwards as ``has_failed_run``.
        """
        if self.dest is not None:
            return self.dest
        primary = self.flag.split()[0].split("/")[0]
        return primary.lstrip("-").replace("-", "_")


@dataclass(frozen=True)
class Cmd:
    """A single table-driven command.

    Attributes:
        group: Top-level group name (``workflows``, ``templates``, ...).
        name: Command name within the group/subgroup.
        method: Dotted SDK method path relative to the client, e.g. ``workflows.list`` or
            ``workflows.runs.start``.
        fallback_methods: Transitional SDK method paths tried in order when ``method`` is absent.
        help: Command help text.
        subgroup: Optional nested sub-Typer (``runs``, ``members``, ``stats``).
        args: Positional arguments, ``[(dest, help)]``; forwarded positionally in order, except that
            one the SDK method takes keyword-only is forwarded by keyword.
        options: Optional flags.
        consts: Constant keyword arguments always injected (e.g. ``context_type="workflow"``).
        unwrap: Output mode -- ``"pager"``, ``"list"``, ``"data"``, or ``"action"``.
        columns: Column order for table rendering (``pager``/``list`` modes).
        success_msg: Message template for ``action``/``data`` modes (``{id}`` substituted).
        destructive: Whether the command mutates/deletes and requires ``--yes`` or confirm.
        redact: Whether the response contains fields in ``_SECRET_FIELDS`` that must be masked.
        gate: Name of a server-side result gate this command can switch on, handled by
            :mod:`onepin._cli._gates`. A gate is not just another filter: it silently changes
            what "no rows" and ``pagination.total`` mean, and an older server drops the
            parameter without erroring, so the gate module verifies the server honors it and
            says what the numbers now describe. Currently only ``"buildable"``.
    """

    group: str
    name: str
    method: str
    help: str
    subgroup: Optional[str] = None
    args: list[tuple[str, str]] = field(default_factory=list)
    options: list[Opt] = field(default_factory=list)
    consts: dict[str, Any] = field(default_factory=dict)
    unwrap: str = "data"
    columns: list[str] = field(default_factory=list)
    success_msg: Optional[str] = None
    destructive: bool = False
    redact: bool = False
    fallback_methods: tuple[str, ...] = ()
    gate: Optional[str] = None

    @property
    def method_paths(self) -> tuple[str, ...]:
        """SDK method paths in resolution order, canonical first."""
        return (self.method, *self.fallback_methods)

    @property
    def path(self) -> tuple[str, ...]:
        """The command path used by the manifest, e.g. ``("workflows", "runs", "list")``."""
        if self.subgroup:
            return (self.group, self.subgroup, self.name)
        return (self.group, self.name)


# --- Shared option fragments -------------------------------------------------------------

_LIMIT = Opt("--limit", "int", 50, help="Max rows to display (>=1).")
# Counted list endpoints page with offset/limit. Only added to commands whose SDK method
# actually accepts it (the contract test in tests/build asserts that per row).
_OFFSET = Opt("--offset", "int", None, help="Zero-based row offset for paging (>=0).")
_JSON = Opt("--json", "bool", False, dest="json_output_local", help="Emit JSON instead of a table.")


def _list_opts(*extra: Opt) -> list[Opt]:
    return [_LIMIT, *extra, _JSON]


# Workflow run status filter / terminal states (SDK exposes run status as raw str; no enum).
_RUN_STATUS = ("draft", "running", "completed", "failed", "paused", "cancelled", "pending")


def _literals(alias: Any) -> tuple[str, ...]:
    """Unwrap a generated ``Union[Literal[...], Any]`` alias into its literal values.

    Choice tuples are derived from the generated types, never hand-listed: a literal copy
    silently goes stale every time the API adds a value, and the contract test that compares
    the two then fails the regen — blocking the whole SDK sync on an unrelated CLI edit.
    Deriving keeps them equal by construction.
    """
    return tuple(value for branch in get_args(alias) for value in get_args(branch) if isinstance(value, str))


_NODE_TYPES: tuple[str, ...] = _literals(NodeType)
# Derived from the generated type so the list never drifts when the API adds a category.
_TEMPLATE_CATEGORIES: tuple[str, ...] = _literals(TemplateCategory)

# Column presets keyed by output model.
# Member filters take the ids as one comma-separated string because that is the SDK keyword's
# type; splitting here would hand the SDK a list it does not accept.
_MEMBER_IDS_HELP = "Comma-separated workspace member user ids (OR-matched)."


def _created_window(noun: str) -> list[Opt]:
    return [
        Opt(
            "--created-after",
            "datetime",
            None,
            transform="datetime",
            help=f"Only {noun} created at or after this ISO 8601 datetime.",
        ),
        Opt(
            "--created-before",
            "datetime",
            None,
            transform="datetime",
            help=f"Only {noun} created at or before this ISO 8601 datetime.",
        ),
    ]


def _voice_profile_opts() -> list[Opt]:
    """Filters over the measured/AI voice profile, shared by `voices list` and `voices facets`."""
    return [
        Opt("--energy", _literals(VoiceEnergy), None, transform="wrap_list", help="Filter by energy."),
        Opt(
            "--control",
            _literals(VoiceControl),
            None,
            transform="wrap_list",
            help="Only voices with a model that supports this control (emotion = has a non-neutral emotion).",
        ),
        Opt(
            "--pace",
            _literals(VoicePaceBand),
            None,
            transform="wrap_list",
            help="Filter by speaking pace relative to the locale's median voice "
            "(slow < 0.9 <= normal <= 1.1 < fast). Voices with no measured pace, including "
            "every workspace-owned voice, are excluded.",
        ),
        Opt(
            "--min-naturalness",
            "int",
            None,
            help="Only voices rated at least this naturalness band (1-5) in a requested --language "
            "(any language when none is given). Unrated voices, including every workspace-owned "
            "voice, are excluded.",
        ),
    ]


_COLS_DICTIONARY = ["id", "word", "locale", "ipa", "type"]
_DICTIONARY_LOCALES = Opt(
    "--locale",
    "str",
    None,
    transform="comma_list",
    help="Filter by locale(s), comma-separated (e.g. en-us,ko-kr). Omit for every locale.",
)


def _dictionary_entry_opts(*, creating: bool) -> list[Opt]:
    return [
        Opt("--word", "str", None, required=creating, help="The word or phrase as it appears in a script."),
        Opt("--locale", "str", None, required=creating, help="BCP-47 locale the entry applies to (e.g. ko-kr)."),
        Opt(
            "--ipa",
            "str",
            None,
            help="Pronunciation in IPA, stored exactly as given. Get candidates with `dictionary suggest` "
            "and hear one with `dictionary preview` first.",
        ),
        Opt("--type", "str", None, help="Free-text category (e.g. brand, person, loanword)."),
        Opt("--description", "str", None, help="Human-readable note (context, source)."),
        _JSON,
    ]


_COLS_WORKFLOW = ["id", "name", "runs_count", "last_run_status", "updated_at"]
_COLS_VOICE = ["id", "name", "provider", "gender", "category"]
_COLS_TEMPLATE = ["id", "name", "category", "is_favorite", "uses_count"]
_COLS_RUN = ["id", "run_number", "status", "finished_steps", "total_steps", "created_at"]
_COLS_UPLOAD = ["id", "filename", "category", "status", "size_bytes"]
_COLS_MEMBER = ["id", "email", "role", "status", "last_active_at"]
_COLS_WORKSPACE = ["id", "name", "slug", "color_idx"]


# === The full command surface ============================================================
# Composites (workflows run/run --watch, uploads create, runs download/download-node,
# workflows definition-schema, schema) are hand-written in commands/* and NOT in this table.

TABLE: list[Cmd] = [
    # --- workflows ----------------------------------------------------------------------
    Cmd(
        "workflows",
        "list",
        "workflows.list",
        "List workflows in the workspace.",
        options=_list_opts(
            _OFFSET,
            Opt("--status", _RUN_STATUS, None, help="Filter by workflow status."),
            Opt("--search", "str", None, help="Substring search over names."),
            Opt(
                "--has-failed-run/--no-has-failed-run",
                "bool",
                None,
                help="Filter by failure history anywhere in the run log, not just the latest run "
                "(--no-has-failed-run returns only workflows that have never failed).",
            ),
            Opt(
                "--last-run-after",
                "datetime",
                None,
                transform="datetime",
                help="Only workflows whose last run was at or after this ISO 8601 datetime.",
            ),
            Opt(
                "--last-run-before",
                "datetime",
                None,
                transform="datetime",
                help="Only workflows whose last run was at or before this ISO 8601 datetime.",
            ),
            *_created_window("workflows"),
            Opt("--created-by", "str", None, help=f"Only workflows created by these members. {_MEMBER_IDS_HELP}"),
            Opt(
                "--touched-by",
                "str",
                None,
                help=f"Only workflows these members created OR ran. {_MEMBER_IDS_HELP}",
            ),
            Opt(
                "--exclude-empty",
                "bool",
                False,
                help="Hide untouched placeholder workflows (default name, no nodes, no chat, no runs).",
            ),
            Opt(
                "--include-definition",
                "bool",
                False,
                help="Include each workflow's full definition graph (off by default: the graphs "
                "dominate the payload and the table does not render them).",
            ),
            Opt("--sort", ("name", "updated_at", "runs_count"), None, transform="wrap_list", help="Sort field."),
            Opt("--order", ("asc", "desc"), None, transform="wrap_list", help="Sort direction."),
        ),
        unwrap="pager",
        columns=_COLS_WORKFLOW,
    ),
    Cmd(
        "workflows",
        "show",
        "workflows.get",
        "Show a single workflow.",
        args=[("workflow_id", "Workflow UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "workflows",
        "create",
        "workflows.create_workflow",
        "Create a workflow.",
        options=[
            Opt("--name", "str", None, required=True, help="Workflow name."),
            Opt("--description", "str", None, help="Workflow description."),
            Opt(
                "--definition",
                "str",
                None,
                dest="definition",
                transform="json_file",
                help="Workflow definition: inline JSON or @path/to/file.json. "
                "Recipe: `nodes list` -> `nodes show <type>` -> `workflows definition-schema`, "
                "or copy `.definition` from `templates show`/`workflows show`.",
            ),
            _JSON,
        ],
        unwrap="data",
        success_msg="Created workflow {id}.",
    ),
    Cmd(
        "workflows",
        "update",
        "workflows.patch_workflow",
        "Update a workflow (partial patch).",
        args=[("workflow_id", "Workflow UUID.")],
        options=[
            Opt("--name", "str", None, help="New name."),
            Opt("--description", "str", None, help="New description."),
            Opt(
                "--definition",
                "str",
                None,
                dest="definition",
                transform="json_file",
                help="New definition: inline JSON or @path/to/file.json.",
            ),
            _JSON,
        ],
        unwrap="data",
        success_msg="Updated workflow {id}.",
    ),
    Cmd(
        "workflows",
        "delete",
        "workflows.delete_workflow",
        "Delete a workflow.",
        args=[("workflow_id", "Workflow UUID.")],
        options=[_JSON],
        unwrap="action",
        success_msg="Deleted workflow {workflow_id}.",
        destructive=True,
    ),
    Cmd(
        "workflows",
        "uploads",
        "workflows.list_workflow_uploads",
        "List a workflow's uploads.",
        args=[("workflow_id", "Workflow UUID.")],
        options=_list_opts(
            _OFFSET,
            Opt(
                # The endpoint's own alias lives under `onepin.workflows`, which the CLI must not
                # import at startup (tests/build/test_fast_startup.py). The upload enum is the
                # same set; test_sdk_contract asserts they stay equal.
                "--category",
                _literals(UploadRequestCategory),
                None,
                help="Only uploads of this category (applied before paging).",
            ),
        ),
        unwrap="pager",
        columns=_COLS_UPLOAD,
    ),
    # --- workflows runs (subgroup) ------------------------------------------------------
    Cmd(
        "workflows",
        "list",
        "workflows.runs.list",
        "List runs for a workflow.",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID.")],
        options=_list_opts(
            _OFFSET,
            Opt("--status", _RUN_STATUS, None, help="Filter by run status."),
            Opt("--search", "str", None, help="Substring search."),
            Opt("--triggered-by", "str", None, help=f"Only runs started by these members. {_MEMBER_IDS_HELP}"),
            *_created_window("runs"),
            Opt("--sort", ("created_at", "started_at", "completed_at", "status"), None, help="Sort field."),
            Opt("--order", ("asc", "desc"), None, help="Sort direction."),
        ),
        unwrap="pager",
        columns=_COLS_RUN,
    ),
    Cmd(
        "workflows",
        "show",
        "workflows.runs.get",
        "Show a single run.",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID."), ("run_id", "Run UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "workflows",
        "status",
        "workflows.runs.status",
        "Show a run's current status.",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID."), ("run_id", "Run UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "workflows",
        "cancel",
        "workflows.runs.cancel",
        "Cancel a running run.",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID."), ("run_id", "Run UUID.")],
        options=[_JSON],
        unwrap="data",
        success_msg="Cancelled run {id}.",
        destructive=True,
    ),
    Cmd(
        "workflows",
        "steps",
        "workflows.runs.steps",
        "List the steps of a run.",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID."), ("run_id", "Run UUID.")],
        options=[
            Opt("--include-result", "bool", False, help="Include each step's full result payload."),
            Opt("--node-type", _NODE_TYPES, None, help="Filter by node type."),
            Opt("--node-id", "str", None, help="Filter by node ID."),
            _JSON,
        ],
        unwrap="list",
        columns=[],
        fallback_methods=("workflows.get_run_steps",),
    ),
    Cmd(
        "workflows",
        "overview",
        "workflows.get_run_overview",
        "Show a run's node overview.",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID."), ("run_id", "Run UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "workflows",
        "data",
        "workflows.get_run_data",
        "Show a run's output data.",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID."), ("run_id", "Run UUID.")],
        options=[
            Opt("--search", "str", None, help="Substring search over output rows."),
            Opt("--language", "str", None, help="Filter by language."),
            Opt(
                "--include-dropped",
                "bool",
                False,
                help="Include validator-rejected cards. Off by default, so without it a line the "
                "user never received is simply absent rather than reported as dropped.",
            ),
            Opt("--limit", "int", None, help="Max rows."),
            Opt("--offset", "int", None, help="Row offset."),
            _JSON,
        ],
        unwrap="data",
    ),
    Cmd(
        "workflows",
        "summary",
        "workflows.runs_summary",
        "Summarize a workflow's runs.",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID.")],
        options=[
            Opt("--from", "datetime", None, dest="from_", transform="datetime", help="Start of window (ISO 8601)."),
            Opt("--to", "datetime", None, dest="to", transform="datetime", help="End of window (ISO 8601)."),
            _JSON,
        ],
        unwrap="data",
    ),
    # --- templates ----------------------------------------------------------------------
    Cmd(
        "templates",
        "list",
        "templates.list",
        "List gallery templates.",
        options=_list_opts(
            _OFFSET,
            Opt(
                "--category",
                _TEMPLATE_CATEGORIES,
                None,
                transform="wrap_list",
                help="Filter by category.",
            ),
            Opt("--search", "str", None, help="Substring search."),
            Opt("--sort", ("popular", "recent", "name"), None, help="Sort order."),
            Opt("--favorites-only", "bool", False, help="Only favorited templates."),
        ),
        unwrap="pager",
        columns=_COLS_TEMPLATE,
    ),
    Cmd(
        "templates",
        "show",
        "templates.get",
        "Show a single template.",
        args=[("template_id", "Template UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "templates",
        "create",
        "templates.create_template",
        "Create a template.",
        options=[
            Opt("--name", "str", None, required=True, help="Template name."),
            Opt("--description", "str", None, help="Template description."),
            Opt(
                "--category",
                _TEMPLATE_CATEGORIES,
                None,
                help="Template category.",
            ),
            Opt(
                "--definition",
                "str",
                None,
                dest="definition",
                transform="json_file",
                help="Definition: inline JSON or @path/to/file.json.",
            ),
            _JSON,
        ],
        unwrap="data",
        success_msg="Created template {id}.",
    ),
    Cmd(
        "templates",
        "update",
        "templates.update_template",
        "Update a template.",
        args=[("template_id", "Template UUID.")],
        options=[
            Opt("--name", "str", None, help="New name."),
            Opt("--description", "str", None, help="New description."),
            Opt("--category", _TEMPLATE_CATEGORIES, None, help="New category."),
            Opt(
                "--definition",
                "str",
                None,
                dest="definition",
                transform="json_file",
                help="New definition: inline JSON or @path/to/file.json.",
            ),
            _JSON,
        ],
        unwrap="data",
        success_msg="Updated template {id}.",
    ),
    Cmd(
        "templates",
        "delete",
        "templates.delete_template",
        "Delete a template.",
        args=[("template_id", "Template UUID.")],
        options=[_JSON],
        unwrap="action",
        success_msg="Deleted template {template_id}.",
        destructive=True,
    ),
    Cmd(
        "templates",
        "clone",
        "templates.clone",
        "Clone a template into a new workflow.",
        args=[("template_id", "Template UUID.")],
        options=[Opt("--name", "str", None, help="Name for the new workflow."), _JSON],
        unwrap="data",
        success_msg="Cloned template into workflow {id}.",
    ),
    Cmd(
        "templates",
        "favorite",
        "templates.favorite_template",
        "Favorite a template.",
        args=[("template_id", "Template UUID.")],
        options=[_JSON],
        unwrap="data",
        success_msg="Favorited template {id}.",
    ),
    Cmd(
        "templates",
        "unfavorite",
        "templates.unfavorite_template",
        "Unfavorite a template.",
        args=[("template_id", "Template UUID.")],
        options=[_JSON],
        unwrap="action",
        success_msg="Unfavorited template {template_id}.",
    ),
    # --- voices -------------------------------------------------------------------------
    Cmd(
        "voices",
        "list",
        "voices.list",
        "List available voices.",
        options=_list_opts(
            _OFFSET,
            Opt("--favorites-only", "bool", False, help="Only favorited voices."),
            Opt("--gender", _literals(VoiceGender), None, transform="wrap_list", help="Filter by gender."),
            Opt("--age", _literals(VoiceAge), None, transform="wrap_list", help="Filter by age band."),
            Opt(
                "--category",
                _literals(VoiceCategory),
                None,
                transform="wrap_list",
                help="Filter by delivery style (news, narration, podcast, ...).",
            ),
            Opt("--accent", _literals(VoiceAccent), None, transform="wrap_list", help="Filter by accent."),
            Opt(
                "--source",
                _literals(ListVoicesRequestSourceItem),
                None,
                transform="wrap_list",
                help="Filter by where the voice came from (platform, or this workspace's own).",
            ),
            Opt(
                # Free-form on purpose: the provider catalog grows server-side (fish_audio,
                # inworld, ...) and a hardcoded choice list goes stale. The server filters
                # unknown providers to an empty result rather than erroring.
                "--provider",
                "str",
                None,
                transform="comma_list",
                multiple=False,
                help="Filter by provider(s), comma-separated (e.g. elevenlabs,fish_audio).",
            ),
            Opt(
                # Free-form for the same reason as --provider: models are per provider and
                # the catalog grows server-side.
                "--model",
                "str",
                None,
                transform="comma_list",
                multiple=False,
                help="Filter by TTS model(s), comma-separated (e.g. arcana,sonic-2).",
            ),
            Opt(
                # Free-form rather than a Choice: the generated language enum carries only
                # regioned locales, but a bare family (`ko`, `en`) is accepted too, so a
                # Choice would reject codes the server honors.
                "--language",
                "str",
                None,
                transform="comma_list",
                multiple=False,
                help="Filter by language code(s), comma-separated (e.g. en-us,ko-kr).",
            ),
            Opt(
                # Off by default and deliberately not tri-state: `buildable=false` IS the server
                # default, so there is nothing for an off-switch to express, and defaulting it ON
                # would shrink every existing caller's catalog without them asking -- including
                # the scripts that parse `--json`.
                "--buildable",
                "bool",
                False,
                requires=("--language",),
                requires_note=(
                    "quality is measured per (provider, model, locale), so there is no answer "
                    "until you say buildable for WHICH locale. Add --language <locale> (e.g. "
                    "--language ko-kr), or drop --buildable to browse the whole catalog."
                ),
                # No `query_fallback` here: the regen that synced the spec gave `voices.list` a
                # native `buildable` keyword, which is the window the bridge existed for.
                help="Only voices this server could actually synthesize for --language right now: "
                "measured above the quality floors, on an enabled and routable provider/model "
                "you can be billed for. Requires --language (quality is measured per locale). "
                "Narrows pagination.total too, so 0 rows means 0 buildable — not an empty "
                "catalog. Excludes transient provider outages, so a run can still fail.",
            ),
            Opt(
                "--search",
                "str",
                None,
                help=(
                    "Free-text voice search over meaning plus name/tags/descriptor, returned "
                    'relevance-ranked — not a plain substring match. Pass a description ("warm, '
                    'unhurried narrator"), not just a name.'
                ),
            ),
            Opt(
                # Plain string, no `wrap_list`: unlike --provider next to it, the SDK keyword is a
                # single `str`, because one wire id is one id. Two rows may still answer to it.
                "--provider-voice-id",
                "str",
                None,
                help=(
                    "Filter to the exact vendor wire id (the value submitted to the provider for "
                    "synthesis). An exact match, not a substring, and invisible to --search: the "
                    "two AND rather than one widening the other. The same id can be held by more "
                    "than one visible row — your own imported voice and the platform catalog row "
                    "— so this can still return several voices; add --provider to narrow to one "
                    "vendor. Ranking is skipped, so --sort/--order apply as on a plain browse."
                ),
            ),
            *_voice_profile_opts(),
            Opt(
                "--sort",
                _literals(ListVoicesRequestSortItem),
                None,
                transform="wrap_list",
                help="Sort field. Ignored while --search is ranking by relevance.",
            ),
            Opt(
                "--order",
                _literals(ListVoicesRequestOrderItem),
                None,
                transform="wrap_list",
                help="Sort direction.",
            ),
        ),
        unwrap="pager",
        columns=_COLS_VOICE,
        gate="buildable",
    ),
    Cmd(
        "voices",
        "facets",
        "voices.get_voice_facets",
        "Show the voice filter values that exist and how many voices each one matches.",
        # Counts are context-aware: each dimension applies every OTHER active filter but not
        # its own selection, so one call answers "what can I still narrow by, and how much is
        # left". The values returned are exactly what `voices list` accepts, which is how a
        # caller stops discovering invalid locale codes by 422.
        #
        # No --buildable here: the endpoint does not take it. Gating a chip needs the LANGUAGE
        # dimension judged per candidate locale, and a language chip self-excludes the very
        # `language` filter the gate is defined against. So these counts stay ungated and can
        # over-count a `voices list --buildable` page -- do not read a chip as a buildable count.
        options=[
            Opt("--favorites-only", "bool", False, help="Scope the counts to favorited voices."),
            Opt("--gender", _literals(VoiceGender), None, transform="wrap_list", help="Filter by gender."),
            Opt("--age", _literals(VoiceAge), None, transform="wrap_list", help="Filter by age band."),
            Opt(
                "--category",
                _literals(VoiceCategory),
                None,
                transform="wrap_list",
                help="Filter by delivery style (news, narration, podcast, ...).",
            ),
            Opt("--accent", _literals(VoiceAccent), None, transform="wrap_list", help="Filter by accent."),
            Opt(
                "--source",
                _literals(ListVoicesRequestSourceItem),
                None,
                transform="wrap_list",
                help="Filter by where the voice came from (platform, or this workspace's own).",
            ),
            Opt(
                "--provider",
                "str",
                None,
                transform="comma_list",
                multiple=False,
                help="Filter by provider(s), comma-separated (e.g. elevenlabs,fish_audio).",
            ),
            Opt(
                "--model",
                "str",
                None,
                transform="comma_list",
                multiple=False,
                help="Filter by TTS model(s), comma-separated (e.g. arcana,sonic-2).",
            ),
            Opt(
                "--language",
                "str",
                None,
                transform="comma_list",
                multiple=False,
                help="Filter by language code(s), comma-separated (e.g. en-us,ko-kr).",
            ),
            Opt("--search", "str", None, help="Scope the counts to a free-text voice search."),
            *_voice_profile_opts(),
            _JSON,
        ],
        unwrap="data",
    ),
    Cmd(
        "voices",
        "show",
        "voices.get",
        "Show a single voice.",
        args=[("voice_id", "Voice UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "voices",
        "similar",
        "voices.similar",
        "List voices similar to a voice.",
        args=[("voice_id", "Voice UUID.")],
        options=[
            Opt("--limit", "int", None, help="Max results."),
            Opt("--language", "str", None, transform="comma_list", help="Language code(s), comma-separated."),
            _JSON,
        ],
        unwrap="list",
        columns=_COLS_VOICE,
    ),
    Cmd(
        "voices",
        "favorite",
        "voices.favorite_voice",
        "Favorite a voice.",
        args=[("voice_id", "Voice UUID.")],
        options=[_JSON],
        unwrap="data",
        success_msg="Favorited voice {id}.",
    ),
    Cmd(
        "voices",
        "unfavorite",
        "voices.unfavorite_voice",
        "Unfavorite a voice.",
        args=[("voice_id", "Voice UUID.")],
        options=[_JSON],
        unwrap="action",
        success_msg="Unfavorited voice {voice_id}.",
    ),
    # --- uploads (confirm/delete; create is a composite) --------------------------------
    Cmd(
        "uploads",
        "confirm",
        "uploads.confirm",
        "Confirm an upload and attach it to a workflow.",
        args=[("upload_id", "Upload UUID.")],
        options=[
            Opt(
                "--workflow-id",
                "str",
                None,
                dest="context_id",
                required=True,
                help="Workflow UUID to attach the upload to.",
            ),
            _JSON,
        ],
        consts={"context_type": "workflow"},
        unwrap="data",
        success_msg="Confirmed upload {id}.",
    ),
    Cmd(
        "uploads",
        "delete",
        "uploads.delete",
        "Delete an upload.",
        args=[("upload_id", "Upload UUID.")],
        options=[
            Opt(
                "--if-unreferenced",
                "bool",
                False,
                help="Keep the upload instead if a live workflow or an in-flight run still uses it.",
            ),
            _JSON,
        ],
        unwrap="action",
        success_msg="Deleted upload {upload_id}.",
        destructive=True,
    ),
    # --- workspace ----------------------------------------------------------------------
    Cmd(
        "workspace",
        "list",
        "workspaces.list_workspaces",
        "List workspaces.",
        options=_list_opts(_OFFSET),
        unwrap="pager",
        columns=_COLS_WORKSPACE,
    ),
    Cmd(
        "workspace",
        "create",
        "workspaces.create_workspace",
        "Create a workspace.",
        options=[
            Opt("--name", "str", None, required=True, help="Workspace name."),
            Opt("--slug", "str", None, help="URL slug."),
            Opt("--color-idx", "int", None, dest="color_idx", help="Color index."),
            _JSON,
        ],
        unwrap="data",
        success_msg="Created workspace {id}.",
    ),
    Cmd(
        "workspace",
        "show",
        "workspaces.get_workspace",
        "Show a workspace.",
        args=[("workspace_id", "Workspace UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "workspace",
        "update",
        "workspaces.update_workspace",
        "Update a workspace.",
        args=[("workspace_id", "Workspace UUID.")],
        options=[
            Opt("--name", "str", None, help="New name."),
            Opt("--slug", "str", None, help="New slug."),
            Opt("--color-idx", "int", None, dest="color_idx", help="New color index."),
            Opt(
                "--routing-price-sensitivity",
                "float",
                None,
                help="Automatic voice selection's price/quality balance "
                "(0.0 = pure quality, 1.0 = pure price, 0.5 = balanced).",
            ),
            Opt(
                "--routing-llm-fit/--no-routing-llm-fit",
                "bool",
                None,
                help="Whether automatic voice selection also weighs how the voice fits the content.",
            ),
            _JSON,
        ],
        unwrap="data",
        success_msg="Updated workspace {id}.",
    ),
    Cmd(
        "workspace",
        "delete",
        "workspaces.delete_workspace",
        "Delete a workspace.",
        args=[("workspace_id", "Workspace UUID.")],
        options=[_JSON],
        unwrap="action",
        success_msg="Deleted workspace {workspace_id}.",
        destructive=True,
    ),
    Cmd(
        "workspace",
        "settings",
        "workspace.get_workspace_settings",
        "Show a workspace's settings.",
        args=[("ws_id", "Workspace UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    # --- workspace members (subgroup) ---------------------------------------------------
    Cmd(
        "workspace",
        "list",
        "workspace_members.list_members",
        "List workspace members.",
        subgroup="members",
        args=[("ws_id", "Workspace UUID.")],
        options=[_JSON],
        unwrap="list",
        columns=_COLS_MEMBER,
    ),
    Cmd(
        "workspace",
        "invite",
        "workspace_members.create_invite",
        "Invite a member.",
        subgroup="members",
        args=[("ws_id", "Workspace UUID.")],
        options=[
            Opt("--email", "str", None, required=True, help="Invitee email."),
            Opt("--role", ("admin", "editor", "viewer"), None, required=True, help="Role to grant."),
            _JSON,
        ],
        unwrap="data",
        success_msg="Invited {email}.",
    ),
    Cmd(
        "workspace",
        "remove",
        "workspace_members.remove_member",
        "Remove a member.",
        subgroup="members",
        args=[("ws_id", "Workspace UUID."), ("member_id", "Member UUID.")],
        options=[_JSON],
        unwrap="action",
        success_msg="Removed member {member_id}.",
        destructive=True,
    ),
    Cmd(
        "workspace",
        "set-role",
        "workspace_members.update_member_role",
        "Change a member's role.",
        subgroup="members",
        args=[("ws_id", "Workspace UUID."), ("member_id", "Member UUID.")],
        options=[Opt("--role", ("admin", "editor", "viewer"), None, required=True, help="New role."), _JSON],
        unwrap="action",
        success_msg="Updated role for member {member_id}.",
    ),
    Cmd(
        "workspace",
        "revoke-invite",
        "workspace_members.revoke_invite",
        "Revoke a pending invite.",
        subgroup="members",
        args=[("ws_id", "Workspace UUID."), ("invite_id", "Invite UUID.")],
        options=[_JSON],
        unwrap="action",
        success_msg="Revoked invite {invite_id}.",
        destructive=True,
    ),
    Cmd(
        "workspace",
        "invite-role",
        "workspace_members.update_invite_role",
        "Change a pending invite's role.",
        subgroup="members",
        args=[("ws_id", "Workspace UUID."), ("invite_id", "Invite UUID.")],
        options=[Opt("--role", ("admin", "editor", "viewer"), None, required=True, help="New role."), _JSON],
        unwrap="data",
        success_msg="Updated invite {id}.",
    ),
    Cmd(
        "workspace",
        "accept",
        "workspace_members.accept_invite",
        "Accept an invite by token.",
        subgroup="members",
        args=[("token", "Invite token.")],
        options=[_JSON],
        unwrap="action",
        success_msg="Accepted invite.",
    ),
    # --- usage --------------------------------------------------------------------------
    Cmd(
        "usage",
        "summary",
        "usage.usage_summary",
        "Usage summary.",
        options=[
            Opt("--range", ("30d", "60d", "90d"), None, help="Time range."),
            Opt(
                "--activity-view",
                ("daily", "weekly", "monthly"),
                None,
                dest="activity_view",
                help="Aggregation granularity.",
            ),
            Opt("--timezone", "str", None, help="IANA timezone."),
            _JSON,
        ],
        unwrap="data",
    ),
    Cmd(
        "usage",
        "by-language",
        "usage.usage_by_language",
        "Usage broken down by language.",
        options=[
            Opt("--range", ("30d", "60d", "90d"), None, help="Time range."),
            Opt(
                "--activity-view",
                ("daily", "weekly", "monthly"),
                None,
                dest="activity_view",
                help="Aggregation granularity.",
            ),
            Opt("--timezone", "str", None, help="IANA timezone."),
            _JSON,
        ],
        unwrap="data",
    ),
    Cmd(
        "usage",
        "activity",
        "usage.usage_activity",
        "Recent workspace activity.",
        options=[
            Opt("--range", ("30d", "60d", "90d"), None, help="Time range."),
            Opt(
                "--type",
                (
                    "workflow_run",
                    "voice_generated",
                    "template_applied",
                    "member_invited",
                    "api_key_created",
                    "settings_changed",
                ),
                None,
                help="Activity type filter.",
            ),
            Opt("--user-id", "str", None, dest="user_id", help="Filter by user UUID."),
            Opt("--limit", "int", None, help="Max rows."),
            Opt("--cursor", "str", None, help="Pagination cursor."),
            Opt("--timezone", "str", None, help="IANA timezone."),
            _JSON,
        ],
        unwrap="list",
        columns=[],
    ),
    # --- nodes --------------------------------------------------------------------------
    Cmd(
        "nodes",
        "list",
        "nodes.list_nodes",
        "List available node types.",
        options=[_JSON],
        unwrap="list",
        columns=[],
    ),
    Cmd(
        "nodes",
        "show",
        # v2, not v1: the v1 node-detail endpoint rejects API-key auth (401 for a key that
        # works everywhere else), and inlines the whole TTS model catalog under
        # options.models_by_provider. v2 takes the same arguments and replaces that tree
        # with a `providers` href.
        "nodes.get_node_detail_v2",
        "Show a node type's detail (runtime options).",
        args=[("node_type", "Node type identifier.")],
        options=[_JSON],
        unwrap="data",
    ),
    # --- providers -----------------------------------------------------------------------
    # Models are a subgroup rather than flat siblings: adjacent singular/plural commands
    # (e.g. `providers models`/`providers model`) make a typo silently run the wrong one.
    Cmd(
        "providers",
        "list",
        "providers.list_catalog_providers",
        "List speech synthesis providers.",
        options=[_JSON],
        unwrap="list",
        columns=["provider", "display_name", "kind", "model_count", "beta"],
    ),
    Cmd(
        "providers",
        "show",
        "providers.get_catalog_provider",
        "Show a single provider.",
        args=[("provider", "Provider identifier.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "providers",
        "list",
        "providers.list_catalog_provider_models",
        "List a provider's models.",
        subgroup="models",
        args=[("provider", "Provider identifier.")],
        options=[_JSON],
        unwrap="list",
        columns=["model", "display_name", "content_type", "voice_count", "beta"],
    ),
    Cmd(
        "providers",
        "show",
        "providers.get_catalog_provider_model",
        "Show a single provider model.",
        subgroup="models",
        args=[("provider", "Provider identifier."), ("model", "Model identifier.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "providers",
        "voices",
        "providers.list_catalog_provider_model_voices",
        "List platform voices for a provider model.",
        subgroup="models",
        args=[("provider", "Provider identifier."), ("model", "Model identifier.")],
        options=_list_opts(
            _OFFSET,
            Opt(
                "--provider-voice-id",
                "str",
                None,
                help="Only the voice with this vendor voice id (at most one row), e.g. to read its "
                "emotion_options without paging the whole list.",
            ),
        ),
        unwrap="pager",
        columns=["id", "name", "gender", "age", "accent"],
    ),
    # --- account -------------------------------------------------------------------------
    # Group is `account`, not `users`: every endpoint is /users/me/* and a `users` group
    # would read as managing other people (that job belongs to `workspace members`).
    Cmd(
        "account",
        "credits",
        "users.get_my_credits",
        "Show the account's credit balance and billing period.",
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "account",
        "plan",
        "users.get_my_plan_limits",
        "Show the plan limits governing the account.",
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "account",
        "show",
        "users.get_current_notification_preferences",
        "Show email notification preferences.",
        subgroup="notifications",
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "account",
        "set",
        "users.update_current_notification_preferences",
        "Update email notification preferences. Passing neither flag leaves preferences unchanged and just returns them.",
        subgroup="notifications",
        options=[
            Opt(
                "--completed-generation-email/--no-completed-generation-email",
                "bool",
                None,
                help="Email when a generation completes.",
            ),
            Opt(
                "--failed-generation-email/--no-failed-generation-email",
                "bool",
                None,
                help="Email when a generation fails.",
            ),
            _JSON,
        ],
        unwrap="data",
    ),
    Cmd(
        "account",
        "templates",
        "users.list_my_templates",
        "List templates created by the account.",
        options=_list_opts(
            _OFFSET,
            Opt("--category", _TEMPLATE_CATEGORIES, None, transform="wrap_list", help="Filter by category."),
            Opt("--search", "str", None, help="Substring search."),
            Opt(
                "--sort",
                _literals(ListMyTemplatesApiV1UsersMeTemplatesGetRequestSort),
                None,
                help="Sort order.",
            ),
            Opt("--favorites-only", "bool", False, help="Only favorited templates."),
        ),
        unwrap="pager",
        columns=_COLS_TEMPLATE,
    ),
    # --- workflows runs (additional subgroup commands) ----------------------------------
    Cmd(
        "workflows",
        "outputs",
        "workflows.get_run_outputs",
        "Show one logical output per sink node in a run.",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID."), ("run_id", "Run UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "workflows",
        "analysis",
        "workflows.get_run_analysis",
        "Show delivery, quality and cost analysis for a run.",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID."), ("run_id", "Run UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    # Neither pause nor resume is destructive: both are reversible, unlike cancel.
    Cmd(
        "workflows",
        "pause",
        "workflows.pause_run",
        "Pause an active run at the next safe checkpoint.",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID."), ("run_id", "Run UUID.")],
        options=[_JSON],
        unwrap="action",
        success_msg="Paused run {run_id}.",
    ),
    Cmd(
        "workflows",
        "resume",
        "workflows.resume_run",
        "Resume a paused run from its last completed wave.",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID."), ("run_id", "Run UUID.")],
        options=[_JSON],
        unwrap="action",
        success_msg="Resumed run {run_id}.",
    ),
    # --- templates (additional commands) ------------------------------------------------
    Cmd(
        "templates",
        "estimate",
        "templates.estimate_template",
        "Estimate the credit cost of running this template.",
        args=[("template_id", "Template UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    # --- workflows (additional top-level commands) --------------------------------------
    Cmd(
        "workflows",
        "validate",
        "workflows.validate_workflow",
        "Validate a workflow definition without saving it.",
        options=[
            Opt(
                "--definition",
                "str",
                None,
                dest="definition",
                required=True,
                transform="json_file",
                help="Definition to validate: inline JSON or @path/to/file.json.",
            ),
            _JSON,
        ],
        unwrap="data",
    ),
    # --- dictionary ------------------------------------------------------------------------
    Cmd(
        "dictionary",
        "list",
        "dictionary.list_dictionary_entries",
        "List pronunciation dictionary entries.",
        options=_list_opts(
            _OFFSET,
            _DICTIONARY_LOCALES,
            Opt(
                "--type",
                "str",
                None,
                transform="comma_list",
                help="Filter by category(ies), comma-separated, matched exactly (e.g. brand,person).",
            ),
            Opt("--sort", _literals(ListDictionaryEntriesApiV1DictionaryGetRequestSort), None, help="Sort field."),
            Opt(
                "--order", _literals(ListDictionaryEntriesApiV1DictionaryGetRequestOrder), None, help="Sort direction."
            ),
        ),
        unwrap="pager",
        columns=_COLS_DICTIONARY,
    ),
    Cmd(
        "dictionary",
        "search",
        "dictionary.search_dictionary_entries",
        "Search dictionary entries by word (case-insensitive substring).",
        args=[("search", "Substring to match against the word.")],
        options=_list_opts(
            _OFFSET,
            _DICTIONARY_LOCALES,
            Opt(
                "--sort",
                _literals(SearchDictionaryEntriesApiV1DictionarySearchGetRequestSort),
                None,
                help="Sort field.",
            ),
            Opt(
                "--order",
                _literals(SearchDictionaryEntriesApiV1DictionarySearchGetRequestOrder),
                None,
                help="Sort direction.",
            ),
        ),
        unwrap="pager",
        columns=_COLS_DICTIONARY,
    ),
    Cmd(
        "dictionary",
        "languages",
        "dictionary.list_dictionary_languages",
        "List the locales that have dictionary entries, with counts.",
        options=[_JSON],
        unwrap="list",
    ),
    Cmd(
        "dictionary",
        "create",
        "dictionary.create_dictionary_entry",
        "Create a dictionary entry.",
        options=_dictionary_entry_opts(creating=True),
        unwrap="data",
        success_msg="Created dictionary entry {id}.",
    ),
    Cmd(
        "dictionary",
        "update",
        "dictionary.update_dictionary_entry",
        "Update a dictionary entry.",
        args=[("entry_id", "Dictionary entry UUID.")],
        options=_dictionary_entry_opts(creating=False),
        unwrap="data",
        success_msg="Updated dictionary entry {id}.",
    ),
    Cmd(
        "dictionary",
        "delete",
        "dictionary.delete_dictionary_entry",
        "Delete a dictionary entry.",
        args=[("entry_id", "Dictionary entry UUID.")],
        options=[_JSON],
        unwrap="action",
        success_msg="Deleted dictionary entry {entry_id}.",
        destructive=True,
    ),
    Cmd(
        "dictionary",
        "suggest",
        "dictionary.suggest_pronunciations",
        "Suggest IPA pronunciations for a word. Nothing is saved.",
        args=[("word", "The word to pronounce.")],
        options=[Opt("--locale", "str", None, required=True, help="BCP-47 locale (e.g. ko-kr)."), _JSON],
        unwrap="data",
    ),
    Cmd(
        "dictionary",
        "preview",
        "dictionary.preview_pronunciation",
        "Speak an IPA string and return a link to the audio (no credits).",
        options=[
            Opt("--ipa", "str", None, required=True, help="The IPA to speak."),
            Opt("--locale", "str", None, required=True, help="BCP-47 locale; picks the engine and voice."),
            _JSON,
        ],
        unwrap="data",
    ),
    Cmd(
        "dictionary",
        "recognize",
        "dictionary.recognize_pronunciation",
        "Read an uploaded recording of a word back as IPA candidates.",
        args=[("upload_id", "Upload UUID of the recording.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "dictionary",
        "scan",
        "dictionary.scan_script_for_dictionary_entries",
        "Find which dictionary entries a script mentions.",
        options=[
            Opt(
                "--script",
                "str",
                None,
                dest="script_text",
                required=True,
                transform="text_file",
                help="The script, inline or @path/to/script.txt.",
            ),
            Opt(
                "--locale",
                "str",
                None,
                required=True,
                help="BCP-47 locale to scan for; entries of its base language are considered too.",
            ),
            _JSON,
        ],
        unwrap="data",
    ),
    # --- workflows (facets, markdown, dictionary exclusions) -------------------------------
    Cmd(
        "workflows",
        "facets",
        "workflows.get_workflow_facets",
        "Show the member filter values for `workflows list` (creators and people involved), with counts.",
        # The ids returned are the ones --created-by/--touched-by take, which is how a caller
        # finds a teammate's user id without leaving the CLI.
        options=[
            Opt("--status", _RUN_STATUS, None, help="Scope the counts to a workflow status."),
            Opt("--search", "str", None, help="Scope the counts to a name search."),
            Opt(
                "--has-failed-run/--no-has-failed-run",
                "bool",
                None,
                help="Scope the counts by failure history.",
            ),
            Opt("--last-run-after", "datetime", None, transform="datetime", help="Last run at or after (ISO 8601)."),
            Opt("--last-run-before", "datetime", None, transform="datetime", help="Last run at or before (ISO 8601)."),
            *_created_window("workflows"),
            Opt("--created-by", "str", None, help=f"Scope to workflows created by these members. {_MEMBER_IDS_HELP}"),
            Opt(
                "--touched-by", "str", None, help=f"Scope to workflows these members created OR ran. {_MEMBER_IDS_HELP}"
            ),
            Opt("--exclude-empty", "bool", False, help="Leave untouched placeholder workflows out of the counts."),
            _JSON,
        ],
        unwrap="data",
    ),
    Cmd(
        "workflows",
        "markdown",
        "workflows.get_workflow_markdown",
        "Render a workflow as a markdown document.",
        args=[("workflow_id", "Workflow UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "workflows",
        "dictionary-exclusions",
        "workflows.get_workflow_dictionary_exclusions",
        "Show which dictionary entries this workflow will NOT apply.",
        args=[("workflow_id", "Workflow UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "workflows",
        "set-dictionary-exclusions",
        "workflows.replace_workflow_dictionary_exclusions",
        "Replace the dictionary entries this workflow refuses (takes effect on the next run).",
        args=[("workflow_id", "Workflow UUID.")],
        options=[
            Opt(
                # Required on purpose: the body is the COMPLETE set, so an omitted list would be
                # indistinguishable from "clear every exclusion".
                "--entries",
                "str",
                None,
                dest="entry_ids",
                required=True,
                transform="comma_list",
                help='The complete set of entry ids to exclude, comma-separated. Pass "" to clear it.',
            ),
            _JSON,
        ],
        unwrap="data",
    ),
    # --- workflows runs (facets, line redo, audio) -----------------------------------------
    Cmd(
        "workflows",
        "facets",
        "workflows.get_run_facets",
        "Show who triggered this workflow's runs, with counts (the ids `runs list --triggered-by` takes).",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID.")],
        options=[
            Opt("--status", _RUN_STATUS, None, help="Scope the counts to a run status."),
            Opt("--search", "str", None, help="Scope the counts to a search."),
            *_created_window("runs"),
            _JSON,
        ],
        unwrap="data",
    ),
    Cmd(
        "workflows",
        "redo-line",
        "workflows.redo_run_line",
        "Regenerate one line of a completed run (spends credits; see redo-line-estimate).",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID."), ("run_id", "Run UUID."), ("line_id", "Line id within the run.")],
        options=[_JSON],
        unwrap="data",
        success_msg="Regenerating the line in run {id}.",
    ),
    Cmd(
        "workflows",
        "redo-line-estimate",
        "workflows.estimate_run_line_redo",
        "Estimate the credits to regenerate one line of a completed run (no run is created).",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID."), ("run_id", "Run UUID."), ("line_id", "Line id within the run.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "workflows",
        "audio-url",
        "workflows.get_run_audio_url",
        "Get a fresh playback URL for one audio output of a run.",
        subgroup="runs",
        args=[("workflow_id", "Workflow UUID."), ("run_id", "Run UUID."), ("audio_id", "Audio output id.")],
        options=[_JSON],
        unwrap="data",
    ),
    # --- voices (recommendations, media clips) ---------------------------------------------
    Cmd(
        "voices",
        "recommend",
        "voices.recommend_voices",
        "Recommend voices for a language: a ranked shortlist, not a catalog page.",
        options=[
            Opt("--language", "str", None, required=True, help="Locale the voices must speak (e.g. ko-kr)."),
            Opt("--limit", "int", None, help="How many to recommend (1-6)."),
            Opt(
                "--style",
                "str",
                None,
                help="How the voice should sound, in plain words (e.g. 'a calm professional woman'). Not a name.",
            ),
            Opt("--gender", _literals(VoiceGender), None, transform="wrap_list", help="Filter by gender."),
            Opt("--age", _literals(VoiceAge), None, transform="wrap_list", help="Filter by age band."),
            Opt("--provider", "str", None, transform="comma_list", help="Filter by provider(s), comma-separated."),
            Opt("--model", "str", None, transform="comma_list", help="Filter by TTS model(s), comma-separated."),
            Opt(
                "--exclude",
                "str",
                None,
                transform="comma_list",
                help="Voice ids already offered, comma-separated, so the next slate skips them.",
            ),
            Opt("--offer-round", "int", None, help="Increment to draw a different slate of equally ranked voices."),
            _JSON,
        ],
        unwrap="list",
        columns=["id", "name", "provider", "recommended_model", "gender"],
    ),
    Cmd(
        "voices",
        "clip-from-media",
        "voices.clip_from_media",
        "Cut the opening of an uploaded video's audio into a clip for `voices similar-to-audio`.",
        args=[("upload_id", "Upload UUID of the video.")],
        options=[_JSON],
        unwrap="data",
    ),
    # --- uploads (playback, transcription) -------------------------------------------------
    Cmd(
        "uploads",
        "playback",
        "uploads.playback",
        "Get a short-lived link that plays an uploaded audio file.",
        args=[("upload_id", "Upload UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "uploads",
        "transcribe-estimate",
        "uploads.estimate_upload_transcription",
        "Show what transcribing a staged recording costs (nothing is charged).",
        args=[("upload_id", "Upload UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "uploads",
        "transcribe",
        "uploads.transcribe_upload",
        "Turn what is said in a staged recording into script lines (spends credits).",
        args=[("upload_id", "Upload UUID.")],
        options=[
            Opt(
                "--max-credits",
                "int",
                None,
                required=True,
                help="The most this may charge, typically the credits `transcribe-estimate` quoted. "
                "A recording that costs more is refused (409) and nothing is charged.",
            ),
            Opt(
                "--language",
                "str",
                None,
                help="ISO 639-1 language of the recording (en, ko) when known; detected otherwise.",
            ),
            _JSON,
        ],
        unwrap="data",
    ),
    # --- workspace (billing view, slug check) ----------------------------------------------
    Cmd(
        "workspace",
        "credits",
        "workspaces.get_workspace_credits",
        "Show the credit balance governing a workspace.",
        args=[("workspace_id", "Workspace UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "workspace",
        "plan",
        "workspaces.get_workspace_plan_limits",
        "Show the plan limits governing a workspace.",
        args=[("workspace_id", "Workspace UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "workspace",
        "subscription",
        "workspaces.get_workspace_subscription",
        "Show the active subscription governing a workspace.",
        args=[("workspace_id", "Workspace UUID.")],
        options=[_JSON],
        unwrap="data",
    ),
    Cmd(
        "workspace",
        "slug-available",
        "workspaces.slug_available",
        "Check whether a workspace slug is available (admin only).",
        args=[("slug", "Candidate slug (trimmed and lowercased before the check).")],
        options=[_JSON],
        unwrap="data",
    ),
    # --- account (timezone) ----------------------------------------------------------------
    Cmd(
        "account",
        "set-timezone",
        "users.update_current_timezone",
        "Set the IANA timezone Onepin uses to send you email at a sensible local hour.",
        args=[("timezone", "IANA timezone name (e.g. Asia/Seoul).")],
        options=[_JSON],
        unwrap="data",
    ),
]

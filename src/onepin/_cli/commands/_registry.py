"""Assemble the full command surface onto the root Typer app.

Wires:
- ``auth`` (login/logout/whoami) -- existing raw-httpx commands, untouched.
- Every table-driven command from :data:`onepin._cli._spec.TABLE`, grouped into sub-Typers
  (with a nested sub-Typer for ``workflows runs``).
- Hand-written composites (``workflows run``, ``uploads create``, run downloads,
  ``workflows definition-schema``).
- The top-level ``schema`` manifest command.
"""

from __future__ import annotations

import typer

from onepin._cli import _dispatch, _manifest
from onepin._cli._spec import TABLE, Cmd
from onepin._cli._update_check import upgrade_check
from onepin._cli.commands import auth, composites, skill

# Per-group help text. Groups not listed fall back to a generic header.
_GROUP_HELP = {
    "workflows": "Create, run, and inspect workflows.",
    "templates": "Browse and manage gallery templates.",
    "voices": "Browse available voices.",
    "uploads": "Manage file uploads (presigned-S3 flow).",
    "workspace": "Manage workspaces, members, and statistics.",
    "usage": "Inspect workspace usage and activity.",
    "nodes": "Inspect available workflow node types.",
    "providers": "Browse the speech synthesis provider and model catalog.",
    "account": "Inspect the signed-in account: credits, plan, notifications, timezone.",
    "dictionary": "Manage the workspace pronunciation dictionary.",
}

_SUBGROUP_HELP = {
    ("workflows", "runs"): "Inspect and control workflow runs.",
    ("workspace", "members"): "Manage workspace members and invites.",
    ("providers", "models"): "Inspect a provider's models.",
    ("account", "notifications"): "View and update email notification preferences.",
}


def register(app: typer.Typer) -> None:
    """Wire auth, all table-driven groups, composites, and the schema command onto ``app``."""
    # auth (unchanged raw-httpx path)
    app.command(name="login")(auth.login)
    app.command(name="logout")(auth.logout)
    app.command(name="whoami")(auth.whoami)

    groups = _build_groups()
    _wire_composites(groups)

    for name, group_app in groups.items():
        app.add_typer(group_app, name=name, help=_GROUP_HELP.get(name, f"Manage {name}."))

    app.command(name="schema", help="Emit the machine-readable JSON manifest of all commands.")(_manifest.schema)

    skill_app = typer.Typer(help="Manage the Onepin agent skill for AI coding tools.", no_args_is_help=True)
    skill_app.command(
        name="install", help="Install the Onepin agent skill (Claude Code, Cursor, Codex, Gemini, Copilot)."
    )(skill.install)
    skill_app.command(name="path", help="Show where the skill is or would be installed.")(skill.path)
    skill_app.command(name="uninstall", help="Remove the installed Onepin agent skill.")(skill.uninstall)
    app.add_typer(skill_app, name="skill", help="Manage the Onepin agent skill for AI coding tools.")

    # Hidden: the /onepin agent skill runs this to drive the upgrade prompt (not user-facing).
    app.command(name="upgrade-check", hidden=True)(upgrade_check)


def _build_groups() -> dict[str, typer.Typer]:
    """Build one sub-Typer per group, with nested sub-Typers for subgroups, from the TABLE."""
    groups: dict[str, typer.Typer] = {}
    subgroups: dict[tuple[str, str], typer.Typer] = {}

    for cmd in TABLE:
        group_app = groups.get(cmd.group)
        if group_app is None:
            group_app = typer.Typer(help=_GROUP_HELP.get(cmd.group, f"Manage {cmd.group}."), no_args_is_help=True)
            groups[cmd.group] = group_app

        target = group_app
        if cmd.subgroup:
            key = (cmd.group, cmd.subgroup)
            sub_app = subgroups.get(key)
            if sub_app is None:
                sub_app = typer.Typer(help=_SUBGROUP_HELP.get(key, f"Manage {cmd.subgroup}."), no_args_is_help=True)
                subgroups[key] = sub_app
                group_app.add_typer(sub_app, name=cmd.subgroup, help=_SUBGROUP_HELP.get(key))
            target = sub_app

        _dispatch.build(target, cmd)

    return groups


def _wire_composites(groups: dict[str, typer.Typer]) -> None:
    """Attach hand-written composites to their groups (creating groups if absent)."""
    workflows = groups.setdefault("workflows", typer.Typer(help=_GROUP_HELP["workflows"], no_args_is_help=True))
    uploads = groups.setdefault("uploads", typer.Typer(help=_GROUP_HELP["uploads"], no_args_is_help=True))
    voices = groups.setdefault("voices", typer.Typer(help=_GROUP_HELP["voices"], no_args_is_help=True))

    workflows.command(name="run", help="Start a workflow run, optionally watching to completion.")(
        composites.workflow_run
    )
    workflows.command(name="duplicate", help="Duplicate a workflow.")(composites.workflow_duplicate)
    workflows.command(name="set-voice", help="Assign a voice to one locale of a workflow's generator.")(
        composites.workflow_set_voice
    )
    workflows.command(name="preview-run", help="Estimate cost of a run without executing.")(
        composites.workflow_preview_run
    )
    workflows.command(name="definition-schema", help="Print the JSON Schema for a workflow definition.")(
        composites.definition_schema
    )

    runs = _find_subgroup(workflows, "runs")
    if runs is None:
        runs = typer.Typer(help=_SUBGROUP_HELP[("workflows", "runs")], no_args_is_help=True)
        workflows.add_typer(runs, name="runs")
    runs.command(name="download", help="Download a run's full export to a file.")(composites.run_download)
    runs.command(name="download-node", help="Download a single node's output to a file.")(composites.run_download_node)

    uploads.command(name="create", help="Upload a file via the presigned-S3 flow.")(composites.upload_create)

    voices.command(name="sample", help="Fetch or play preview audio for one or more voices.")(composites.voices_sample)
    voices.command(name="similar-to-audio", help="Find the catalog voices that sound most like an audio clip.")(
        composites.voices_similar_to_audio
    )
    voices.command(name="measure-pace", help="Measure how fast an audio clip is spoken.")(
        composites.voices_measure_pace
    )

    dictionary = groups.setdefault("dictionary", typer.Typer(help=_GROUP_HELP["dictionary"], no_args_is_help=True))
    dictionary.command(name="import", help="Create many dictionary entries from a CSV or JSON file.")(
        composites.dictionary_import
    )


def _find_subgroup(parent: typer.Typer, name: str) -> typer.Typer | None:
    """Find an already-registered sub-Typer by name on a parent Typer."""
    for info in parent.registered_groups:
        if info.name == name and info.typer_instance is not None:
            return info.typer_instance
    return None


__all__ = ["register", "Cmd"]

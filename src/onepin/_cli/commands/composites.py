"""Hand-written composite commands that don't fit the table-driven dispatcher.

These have bespoke control flow (polling, file I/O, multi-step S3 upload, local schema
emit) that the declarative TABLE cannot express. Each lazy-imports the SDK context so the
fast-startup guarantee holds.
"""

from __future__ import annotations

import enum
import json
import time
from pathlib import Path
from typing import Any, Optional

import typer

from onepin._cli._ctx import CliError, api_errors, get_client, output_json, to_jsonable
from onepin._cli.render import render_json, render_table

# Run states that end polling. SDK reports run status as a raw str (no enum to import);
# this is the documented drift risk, covered by the SDK contract test.
TERMINAL_RUN_STATES = frozenset({"completed", "failed", "cancelled"})


# Choice options here are str Enums rather than `click.Choice`: Typer vendors its own click, so a
# real click.Choice's BadParameter escapes as a traceback instead of a usage error. Hand-listed
# because a class is what mypy accepts as an annotation; test_sdk_contract keeps both equal to
# the generated aliases.
class DictionaryMode(str, enum.Enum):
    ALL = "all"
    NONE = "none"
    SELECTED = "selected"


class DownloadFormat(str, enum.Enum):
    ZIP = "zip"
    SINGLE = "single"
    SRT = "srt"
    VTT = "vtt"


_DICTIONARY_HELP = (
    "Which workspace dictionary entries this run may apply: all, none, or selected (with "
    "--dictionary-entries). Omit to use the workflow's saved settings."
)
_DICTIONARY_ENTRIES_HELP = "Comma-separated dictionary entry ids to apply; implies --dictionary selected."


# === workflows run [--watch] =============================================================


def workflow_run(
    workflow_id: str = typer.Argument(..., help="Workflow UUID."),
    script: Optional[str] = typer.Option(
        None, "--script", help="Run-scoped script text; overrides the saved script for this run only."
    ),
    source_language: Optional[str] = typer.Option(
        None, "--source-language", help="BCP-47 language of --script (e.g. en-us); defaults to the saved language."
    ),
    dictionary: Optional[DictionaryMode] = typer.Option(None, "--dictionary", help=_DICTIONARY_HELP),
    dictionary_entries: Optional[str] = typer.Option(None, "--dictionary-entries", help=_DICTIONARY_ENTRIES_HELP),
    max_outcome_rates: Optional[str] = typer.Option(
        None,
        "--max-outcome-rates",
        help="Refuse the run (409) if any per-unit rate is now higher than these: JSON "
        '{"<node_type>": <credits_per_unit>} inline or @path.json, typically the outcome_charges '
        "rates `preview-run` quoted. A ceiling only; it never lowers the charge.",
    ),
    watch: bool = typer.Option(False, "--watch", help="Poll run status until a terminal state."),
    timeout: float = typer.Option(300.0, "--timeout", help="Max seconds to watch before giving up."),
    json_output_local: bool = typer.Option(False, "--json", help="Emit JSON instead of text."),
) -> None:
    """Start a workflow run, optionally polling until it finishes.

    Without ``--watch``, prints the started run and exits. With ``--watch``, polls
    ``runs.status`` every 2s up to ``--timeout`` seconds; a terminal state exits 0
    (or 1 if failed), a timeout exits 1, and Ctrl-C prints the last status and exits 130.
    """
    run_kwargs = _run_scoped_kwargs(script, source_language, dictionary, dictionary_entries)
    rates = _parse_outcome_rates(max_outcome_rates)
    if rates is not None:
        run_kwargs["max_outcome_rates"] = rates

    json_on = output_json(json_output_local)
    with api_errors(json_on):
        client = get_client()
        kwargs = _maybe_workspace(client.workflows.runs.start)
        kwargs.update(run_kwargs)
        started = client.workflows.runs.start(workflow_id, **kwargs)
        run = to_jsonable(getattr(started, "data", started))
        run_id = run.get("id") if isinstance(run, dict) else None

        if not watch or run_id is None:
            _emit_run(run, json_on, "Started run {id}.")
            return

        deadline = time.monotonic() + timeout
        last = run
        try:
            while True:
                status = last.get("status") if isinstance(last, dict) else None
                if status in TERMINAL_RUN_STATES:
                    break
                if time.monotonic() >= deadline:
                    _emit_run_error("TIMEOUT", "Timed out watching run.", last, json_on, "Timed out watching run {id}.")
                    raise SystemExit(1)
                time.sleep(2)
                status_kwargs = _maybe_workspace(client.workflows.runs.status)
                resp = client.workflows.runs.status(workflow_id, run_id, **status_kwargs)
                last = to_jsonable(getattr(resp, "data", resp))
        except KeyboardInterrupt:
            _emit_run_error("INTERRUPTED", "Interrupted.", last, json_on, "Interrupted while watching run {id}.")
            raise SystemExit(130) from None

        _emit_run(last, json_on, "Run {id} finished: {status}.")
        if isinstance(last, dict) and last.get("status") == "failed":
            raise SystemExit(1)


def _emit_run_error(
    code: str,
    message: str,
    run: Any,
    json_on: bool,
    template: str,
) -> None:
    """Emit a watch-mode failure (timeout / interrupt) as a structured error or plain text."""
    import sys

    context = run if isinstance(run, dict) else {}
    status = context.get("status", "")
    if json_on:
        envelope: dict[str, Any] = {
            "error": {"code": code, "message": message},
            "meta": {"last_status": status},
        }
        print(json.dumps(envelope, indent=2, default=str), file=sys.stderr)
    else:
        typer.echo(template.format(id=context.get("id", ""), status=status), err=True)


def _emit_run(run: Any, json_on: bool, template: str) -> None:
    """Emit a successful watch-mode result."""
    if json_on:
        render_json(run)
        return
    context = run if isinstance(run, dict) else {}
    typer.echo(template.format(id=context.get("id", ""), status=context.get("status", "")))


# === workflows preview-run ===============================================================


def workflow_preview_run(
    workflow_id: str = typer.Argument(..., help="Workflow UUID."),
    script: Optional[str] = typer.Option(
        None, "--script", help="Price this script text instead of the saved one (same as `run --script`)."
    ),
    source_language: Optional[str] = typer.Option(
        None, "--source-language", help="BCP-47 language of --script (e.g. en-us); defaults to the saved language."
    ),
    dictionary: Optional[DictionaryMode] = typer.Option(None, "--dictionary", help=_DICTIONARY_HELP),
    dictionary_entries: Optional[str] = typer.Option(None, "--dictionary-entries", help=_DICTIONARY_ENTRIES_HELP),
    json_output_local: bool = typer.Option(False, "--json", help="Emit JSON instead of text."),
) -> None:
    """Estimate the credit cost of a run without executing it.

    Takes the same run-scoped overrides as ``workflows run``, and for the same reason: a
    workflow whose script node is empty is *valid to run* with ``--script`` but cannot be
    priced without it (the estimate has no text to count, so the server answers
    ``VALIDATION_ERROR``). Passing the same ``--script``/``--source-language`` you intend to
    run prices the operation that will actually be charged, rather than the saved definition
    that will not.

    No run is created and no credits are consumed.
    """
    from onepin._cli._dispatch import _render_keyvalue

    run_kwargs = _run_scoped_kwargs(script, source_language, dictionary, dictionary_entries)
    json_on = output_json(json_output_local)
    with api_errors(json_on):
        client = get_client()
        kwargs = _maybe_workspace(client.workflows.preview_run)
        kwargs.update(run_kwargs)
        resp = client.workflows.preview_run(workflow_id, **kwargs)
        payload = to_jsonable(getattr(resp, "data", resp))
        if json_on:
            render_json(payload)
            return
        _render_keyvalue(payload)


# === uploads create ======================================================================


def upload_create(
    file: str = typer.Option(..., "--file", help="Path to the file to upload."),
    category: str = typer.Option(..., "--category", help="Upload category: script or dictionary."),
    json_output_local: bool = typer.Option(False, "--json", help="Emit JSON instead of text."),
) -> None:
    """Upload a file via the presigned-S3 flow (create -> PUT bytes).

    Reads the whole file into memory (large-file streaming is out of scope), requests a
    presigned URL, and PUTs the bytes. Prints the upload id; run ``uploads confirm`` next.
    """
    import httpx

    json_on = output_json(json_output_local)
    if category not in ("script", "dictionary"):
        with api_errors(json_on):
            raise CliError("INVALID_CATEGORY", "Category must be 'script' or 'dictionary'.")

    path = Path(file)
    with api_errors(json_on):
        try:
            payload = path.read_bytes()
        except (FileNotFoundError, IsADirectoryError) as exc:
            raise CliError("FILE_NOT_FOUND", f"File not found: {file}") from exc
        except PermissionError as exc:
            raise CliError("PERMISSION_DENIED", f"Permission denied: {file}") from exc

        client = get_client()
        create_kwargs = _maybe_workspace(client.uploads.create)
        created = client.uploads.create(filename=path.name, category=category, **create_kwargs)
        data = getattr(created, "data", created)
        upload = getattr(data, "upload", None)
        upload_url = getattr(data, "upload_url", None)
        if upload is None or not upload_url:
            raise CliError("UPLOAD_FAILED", "Server did not return a presigned upload URL.")
        content_type = getattr(upload, "content_type", None) or "application/octet-stream"
        upload_id = getattr(upload, "id", None)

        try:
            put = httpx.put(upload_url, content=payload, headers={"Content-Type": content_type}, timeout=60.0)
        except (httpx.ConnectError, httpx.TimeoutException) as exc:
            raise CliError("UPLOAD_FAILED", f"Could not upload to storage: {exc}") from exc
        if put.status_code >= 400:
            raise CliError(
                "UPLOAD_FAILED",
                f"Storage rejected the upload (HTTP {put.status_code}). The presigned URL may have expired.",
            )

        if json_on:
            render_json({"ok": True, "id": upload_id})
        else:
            typer.echo(f"Uploaded {path.name} as upload {upload_id}. Run `onepin uploads confirm {upload_id}`.")


# === workflows set-voice =================================================================

_GENERATOR_TYPE = "operator_generator"


def workflow_set_voice(
    workflow_id: str = typer.Argument(..., help="Workflow UUID."),
    locale: str = typer.Option(..., "--locale", help="BCP-47 locale slot to assign (e.g. ko-kr)."),
    voice: str = typer.Option(..., "--voice", help="Catalog voice UUID (the `id` column of `voices list`)."),
    model: Optional[str] = typer.Option(None, "--model", help="TTS model; defaults to one that supports the locale."),
    node_id: Optional[str] = typer.Option(None, "--node-id", help="Generator node, when the graph has several."),
    json_output_local: bool = typer.Option(False, "--json", help="Emit JSON instead of text."),
) -> None:
    """Point one locale of a workflow's generator at a different voice.

    This is a **permanent edit to the saved workflow** — every future run uses the new voice,
    and there is no run-scoped voice override to reach for instead. Duplicate the workflow
    first if the original has to survive.

    It exists so that changing a voice does not require reading the whole definition out,
    editing a nested map by hand and writing all of it back: that path rewrites every node on
    every edit, and a single mistake in it costs the user their graph. Here only the one
    `voice_map` entry moves. The previous assignment is printed, so the change is visible and
    can be put back.
    """
    json_on = output_json(json_output_local)
    with api_errors(json_on):
        client = get_client()
        current = client.workflows.get(workflow_id, **_maybe_workspace(client.workflows.get))
        workflow = to_jsonable(getattr(current, "data", current)) or {}
        definition = workflow.get("definition") or {}
        node = _generator_node(definition, node_id)

        voice_row = to_jsonable(getattr(client.voices.get(voice, **_maybe_workspace(client.voices.get)), "data", None))
        assignment = _voice_assignment(voice_row, locale, model)

        config = node.setdefault("config", {}) or {}
        node["config"] = config
        voice_map = dict(config.get("voice_map") or {})
        previous = voice_map.get(locale)
        voice_map[locale] = [assignment]
        config["voice_map"] = voice_map

        updated = client.workflows.patch_workflow(
            workflow_id, definition=definition, **_maybe_workspace(client.workflows.patch_workflow)
        )
        result = to_jsonable(getattr(updated, "data", updated))

        if json_on:
            render_json(
                {
                    "workflow": result,
                    "node_id": node.get("id"),
                    "locale": locale,
                    "voice": assignment,
                    "previous": previous,
                }
            )
            return
        typer.echo(
            f"Set {locale} to {assignment['voice_name']} "
            f"({assignment['provider']}/{assignment['model']}) on node {node.get('id')}."
        )
        typer.echo(f"Previous: {_describe_assignment(previous)}")
        typer.echo("This changed the saved workflow; every future run uses the new voice.")


def _generator_node(definition: dict[str, Any], node_id: Optional[str]) -> dict[str, Any]:
    """Locate the generator node to edit, refusing to guess when the graph has more than one."""
    nodes: list[dict[str, Any]] = ((definition.get("graph") or {}).get("nodes")) or []
    generators = [node for node in nodes if node.get("type") == _GENERATOR_TYPE]
    if node_id is not None:
        for node in generators:
            if node.get("id") == node_id:
                return node
        known = ", ".join(str(node.get("id")) for node in generators) or "none"
        raise CliError("NOT_FOUND", f"No {_GENERATOR_TYPE} node {node_id} in this workflow. Present: {known}.")
    if not generators:
        raise CliError("NOT_FOUND", f"This workflow has no {_GENERATOR_TYPE} node, so it has no voice to set.")
    if len(generators) > 1:
        ids = ", ".join(str(node.get("id")) for node in generators)
        raise CliError("AMBIGUOUS_NODE", f"This workflow has {len(generators)} generators; pass --node-id ({ids}).")
    return generators[0]


def _locale_supported(locale: str, declared: list[str]) -> bool:
    """True when ``locale`` is covered by a declared locale list, family-aware.

    A declared list carries whatever the voice registered, and a bare family is a legal
    entry: the API counts ``ko`` as official because ``ko-kr`` is, and ``voices list
    --language ko-kr`` returns voices that declared only ``ko``. Exact-matching here would
    reject, with "does not support ko-kr", precisely the voices the discovery command just
    recommended — and leave the hand-edited ``workflows update --definition`` path as the
    only way to assign them, which is what this command exists to avoid.
    """
    wanted = locale.casefold()
    family = wanted.split("-", 1)[0]
    for entry in declared:
        declared_locale = str(entry).casefold()
        if declared_locale == wanted or declared_locale == family:
            return True
        # A declared region also covers a bare family asked for: `ko` against `ko-kr`.
        if declared_locale.split("-", 1)[0] == wanted:
            return True
    return False


def _voice_assignment(voice_row: Optional[dict[str, Any]], locale: str, model: Optional[str]) -> dict[str, Any]:
    """Build a VoiceAssignment from a catalog row, checking it can actually speak the locale.

    The two id fields are not interchangeable and getting them backwards is the classic way to
    write a definition that saves and then fails at run time: ``voice_id`` is the provider's own
    id, ``catalog_voice_id`` is the catalog UUID the caller passed.
    """
    if not voice_row:
        raise CliError("NOT_FOUND", "Voice not found.")
    if voice_row.get("is_active") is False:
        raise CliError("VALIDATION_ERROR", f"Voice {voice_row.get('name')} is not active and cannot be assigned.")

    supported = voice_row.get("supported_languages") or []
    if supported and not _locale_supported(locale, supported):
        raise CliError(
            "VALIDATION_ERROR",
            f"{voice_row.get('name')} does not support {locale}. It supports: {', '.join(supported)}.",
        )

    capabilities = voice_row.get("model_capabilities") or []
    chosen = model or _default_model(capabilities, voice_row, locale)
    _check_model(capabilities, chosen, locale, voice_row)

    return {
        "voice_id": voice_row["provider_voice_id"],
        "catalog_voice_id": voice_row["id"],
        "provider": voice_row["provider"],
        "model": chosen,
        "voice_name": voice_row.get("name"),
    }


def _default_model(capabilities: list[dict[str, Any]], voice_row: dict[str, Any], locale: str) -> str:
    """First model that covers the locale; a model with unknown coverage is a last resort."""
    for capability in capabilities:
        if _locale_supported(locale, capability.get("supported_languages") or []):
            return str(capability["model"])
    for capability in capabilities:
        if not capability.get("languages_known"):
            return str(capability["model"])
    models = voice_row.get("supported_models") or []
    if models:
        return str(models[0])
    raise CliError("VALIDATION_ERROR", f"{voice_row.get('name')} lists no usable model for {locale}.")


def _check_model(capabilities: list[dict[str, Any]], model: str, locale: str, voice_row: dict[str, Any]) -> None:
    """Reject a model that is known not to cover the locale; stay quiet when coverage is unknown."""
    for capability in capabilities:
        if capability.get("model") != model:
            continue
        languages = capability.get("supported_languages") or []
        # languages_known=False means the API cannot enumerate coverage — not that there is none.
        if capability.get("languages_known") and not _locale_supported(locale, languages):
            raise CliError(
                "VALIDATION_ERROR",
                f"Model {model} does not cover {locale} for {voice_row.get('name')}"
                + (f" (it covers: {', '.join(languages)})." if languages else "."),
            )
        return
    known = ", ".join(str(capability.get("model")) for capability in capabilities)
    if known:
        raise CliError("VALIDATION_ERROR", f"{voice_row.get('name')} has no model {model}. It has: {known}.")


def _describe_assignment(previous: Any) -> str:
    """Describe the assignment(s) being replaced, so they can be restored.

    A locale slot holds a *list* of ``VoiceAssignment``, not one, and this command replaces
    the whole list. Printing only the first entry would quietly lose the rest: the caller is
    told the change is reversible, so every entry that was there has to be in the line that
    says what was there.
    """
    if not previous:
        return "nothing (this locale had no voice assigned)."
    entries = previous if isinstance(previous, list) else [previous]
    if not all(isinstance(entry, dict) for entry in entries):
        return json.dumps(previous, default=str)
    return "; ".join(_describe_entry(entry) for entry in entries) + "."


def _describe_entry(entry: dict[str, Any]) -> str:
    name = entry.get("voice_name") or entry.get("catalog_voice_id") or entry.get("voice_id")
    return f"{name} ({entry.get('provider')}/{entry.get('model')}), catalog id {entry.get('catalog_voice_id')}"


# === workflows duplicate =================================================================


def workflow_duplicate(
    workflow_id: str = typer.Argument(..., help="Workflow UUID."),
    name: Optional[str] = typer.Option(None, "--name", help="Name for the copy (default: the original + ' (Copy)')."),
    json_output_local: bool = typer.Option(False, "--json", help="Emit JSON instead of text."),
) -> None:
    """Copy a workflow, optionally naming the copy.

    Duplicating is the way to change a saved voice without touching the original, so the copies
    accumulate — and the API names every one of them ``<original> (Copy)``, which makes a list of
    them indistinguishable. ``--name`` is applied as a follow-up patch because the duplicate
    endpoint takes no name.
    """
    if name is not None and not name.strip():
        # Validate before duplicating, not after: a blank name that surfaced later would leave
        # a stray copy behind. Distinguishing "not passed" from "passed empty" also keeps
        # --name "" from silently reporting a rename that never happened. BadParameter rather
        # than CliError so a usage mistake exits 2, not the 1 that means "the API failed".
        raise typer.BadParameter("--name must not be blank.")

    json_on = output_json(json_output_local)
    with api_errors(json_on):
        client = get_client()
        created = client.workflows.duplicate_workflow(
            workflow_id, **_maybe_workspace(client.workflows.duplicate_workflow)
        )
        workflow = to_jsonable(getattr(created, "data", created))
        new_id = workflow.get("id") if isinstance(workflow, dict) else None

        if name is not None and new_id:
            try:
                renamed = client.workflows.patch_workflow(
                    new_id, name=name, **_maybe_workspace(client.workflows.patch_workflow)
                )
            except Exception as exc:  # noqa: BLE001 - the copy exists; its id must not be lost
                # Two calls, no transaction. Naming the id is the difference between a copy the
                # user can find and fix, and an orphan they have to go hunting for.
                raise CliError(
                    "RENAME_FAILED",
                    f"Duplicated into {new_id}, but renaming it failed: {exc}. The copy exists under its default name.",
                ) from exc
            workflow = to_jsonable(getattr(renamed, "data", renamed))

        if json_on:
            render_json(workflow)
        else:
            typer.echo(f"Duplicated workflow into {workflow.get('id', '')}.")


# === voices sample =======================================================================

# Extensions for the content types the preview endpoint reports. Anything else falls back to
# the URL's own suffix, then to .mp3 — the sample is still written, just named conservatively.
_AUDIO_EXTENSIONS = {
    "audio/mpeg": ".mp3",
    "audio/mp3": ".mp3",
    "audio/wav": ".wav",
    "audio/x-wav": ".wav",
    "audio/wave": ".wav",
    "audio/ogg": ".ogg",
    "audio/webm": ".webm",
    "audio/flac": ".flac",
    "audio/aac": ".aac",
}


def voices_sample(
    voice_ids: list[str] = typer.Argument(..., help="One or more voice UUIDs to audition."),
    language: Optional[str] = typer.Option(
        None, "--language", help="BCP-47 locale to hear the voice in (e.g. ko-kr). Falls back to its default sample."
    ),
    model: Optional[str] = typer.Option(None, "--model", help="Prefer a specific TTS model (e.g. sonic-2)."),
    out: Optional[str] = typer.Option(None, "--out", help="Write a single sample to this file path."),
    out_dir: Optional[str] = typer.Option(None, "--out-dir", help="Write one file per voice into this directory."),
    play: bool = typer.Option(False, "--play", help="Play each sample with the OS audio player."),
    force: bool = typer.Option(False, "--force", help="Overwrite existing files."),
    json_output_local: bool = typer.Option(False, "--json", help="Emit JSON instead of text."),
) -> None:
    """Fetch (and optionally play) voice preview audio, for several voices in one call.

    A voice is chosen by ear, and a tag list is not an audition: passing every shortlisted id
    at once is what makes comparing them practical. Each sample URL is minted fresh by this
    command and is valid for about an hour, so an expired link is re-signed by running it
    again rather than by hunting for a refresh flag.

    ``--play`` names each voice on its own line immediately before its clip starts, because a
    shortlist played in one call is otherwise a run of anonymous audio; a summary printed once
    the sound has stopped names them too late to be of any use.

    With neither ``--out``/``--out-dir`` nor ``--play`` it prints what it found — name, the
    locale actually served, the model, and the URL — which is also the shape to hand to a user
    when there is no audio device.
    """
    # Flag conflicts are usage errors, so they exit 2 like every other bad-parameter case
    # (see `_validate_offset`). Raising CliError here would exit 1, which the documented
    # contract reserves for API/runtime failures — an agent branching on the code would
    # retry a mistyped command as though the server had blipped.
    if out and out_dir:
        raise typer.BadParameter("Pass either --out or --out-dir, not both.")
    if out and len(voice_ids) > 1:
        raise typer.BadParameter(f"--out names a single file but {len(voice_ids)} voices were given; use --out-dir.")
    if model is not None and language is None:
        # `--model` only reaches the wire on the preview call, which is keyed by locale.
        # Without --language the run silently falls back to the voice's default clip and
        # the model is dropped — so the caller would compare audio from a model they did
        # not pick, then wire that model into a voice_map.
        raise typer.BadParameter("--model requires --language.")

    json_on = output_json(json_output_local)
    with api_errors(json_on):
        if out_dir and not Path(out_dir).is_dir():
            raise CliError("DIRECTORY_NOT_FOUND", f"Directory does not exist: {out_dir}")
        if model and language is None:
            # --model only reaches the SDK through voices.preview, whose `language` is a
            # required keyword. Without --language the command falls back to the voice's
            # default sample, which was synthesized with whatever model it was synthesized
            # with -- so accepting --model here would report a model the user never heard.
            raise CliError("INVALID_ARGUMENTS", "--model only applies to a per-locale preview; pass --language too.")

        client = get_client()
        rows = [_voice_sample_row(client, voice_id, language, model) for voice_id in voice_ids]

        destinations = _sample_destinations(rows, out, out_dir, play)
        for row, destination in zip(rows, destinations, strict=True):
            if destination is not None:
                row["path"] = str(_write_sample(row["sample_url"], destination, force=force))

        if play:
            total = len(rows)
            for index, row in enumerate(rows, start=1):
                # Named *before* its clip, not in a summary afterwards: a shortlist played in one
                # call is only followable by ear if the label lands while that voice is speaking.
                if not json_on:
                    typer.echo(f"Playing {index}/{total} {_sample_label(row)}: {row['path']}")
                _play_audio(Path(row["path"]), json_on)
            if json_on:
                render_json(rows)
            return

        _emit_samples(rows, json_on)


def _voice_sample_row(client: Any, voice_id: str, language: Optional[str], model: Optional[str]) -> dict[str, Any]:
    """Resolve one voice to a playable sample, falling back to its default sample.

    ``voices.preview`` is per-locale and 404s when a voice has no preview recorded *in that
    locale* — which is not the same claim as "this voice cannot speak it" (``supported_languages``
    is the claim about ability; ``preview_locales`` is what this endpoint will serve). So a 404
    degrades to the voice's own ``sample_url``, in whatever language that happens to be, and the
    row records the substitution so the caller can say so rather than mislabel what was heard.
    """
    from onepin._cli._dispatch import _is_not_found

    if language is not None:
        preview_kwargs = _maybe_workspace(client.voices.preview)
        try:
            resp = client.voices.preview(voice_id, language=language, model=model, **preview_kwargs)
        except Exception as exc:  # noqa: BLE001 - only a 404 degrades; everything else propagates
            # The endpoint declares 422 only, so Fern raises a bare ApiError for 404 rather than
            # NotFoundError — match on the status, not the class.
            if not _is_not_found(exc):
                raise
        else:
            data = to_jsonable(getattr(resp, "data", resp))
            return {
                "voice_id": voice_id,
                "name": data.get("name"),
                "locale": data.get("locale"),
                "model": data.get("model"),
                "sample_url": data.get("sample_url"),
                "content_type": data.get("content_type"),
                "fallback": False,
            }

    get_kwargs = _maybe_workspace(client.voices.get)
    data = to_jsonable(getattr(client.voices.get(voice_id, **get_kwargs), "data", None))
    sample_url = (data or {}).get("sample_url")
    if not sample_url:
        raise CliError(
            "NO_SAMPLE",
            f"No preview audio for voice {voice_id}"
            + (f" in {language}, and it has no default sample either." if language else "."),
        )
    return {
        "voice_id": voice_id,
        "name": (data or {}).get("name"),
        # Unknown, and said so rather than guessed. `sample_url` is the voice's default clip,
        # "whose spoken language is not guaranteed" (VoiceOut.sample_url), and the field that
        # would name a served locale — `language_sample_locale` — is null unless the request
        # carried `language=`, which `voices.get` has no parameter for. Reporting it here
        # would label every default clip with `None`; labelling it as unknown is the honest
        # claim, and `fallback` is what tells the caller the request was not met.
        "locale": None,
        "model": None,
        "sample_url": sample_url,
        "content_type": None,
        "fallback": language is not None,
    }


def _sample_destinations(
    rows: list[dict[str, Any]], out: Optional[str], out_dir: Optional[str], play: bool
) -> list[Optional[Path]]:
    """Plan where every row's audio lands, resolving name collisions before anything is written.

    Voice display names are not unique — two providers both ship a "Sarah" — so a stem built
    from name + locale collides, and the loop would write both rows to one path, report two
    files, and exit 0 having silently dropped one sample. Stems are therefore planned as a set:
    only the ones that actually collide get their voice id appended, so the common case keeps
    readable filenames and no row can overwrite another.
    """
    if out:
        return [Path(out)] * len(rows)
    if not out_dir and not play:
        return [None] * len(rows)

    stems = [_sample_stem(row) for row in rows]
    duplicated = {stem for stem in stems if stems.count(stem) > 1}
    names = [
        f"{stem}-{row['voice_id']}{_audio_extension(row)}" if stem in duplicated else f"{stem}{_audio_extension(row)}"
        for stem, row in zip(stems, rows, strict=True)
    ]
    if out_dir:
        return [Path(out_dir) / name for name in names]

    # Play-only: throwaway files, because the macOS player takes a path and not a URL. One
    # directory for the whole invocation rather than one per row — the paths are reported to
    # the caller and so have to outlive the process, which makes every one of them a leak;
    # auditioning a five-voice shortlist should cost one of them, not five.
    import tempfile

    scratch = Path(tempfile.mkdtemp(prefix="onepin-sample-"))
    return [scratch / name for name in names]


def _sample_stem(row: dict[str, Any]) -> str:
    """A filesystem-safe stem from the voice name + locale, falling back to the id.

    The name is server-supplied and can carry separators or spaces, so it is filtered down to
    a conservative character set rather than trusted into a path.
    """
    parts = [str(row.get("name") or ""), str(row.get("locale") or "")]
    raw = "-".join(part for part in parts if part)
    safe = "".join(char if char.isalnum() or char in "._-" else "-" for char in raw).strip("-.")
    return safe or str(row["voice_id"])


def _audio_extension(row: dict[str, Any]) -> str:
    content_type = (row.get("content_type") or "").split(";")[0].strip().lower()
    if content_type in _AUDIO_EXTENSIONS:
        return _AUDIO_EXTENSIONS[content_type]
    suffix = Path(str(row["sample_url"]).split("?", 1)[0]).suffix.lower()
    return suffix if suffix in set(_AUDIO_EXTENSIONS.values()) else ".mp3"


def _write_sample(url: str, dest: Path, *, force: bool) -> Path:
    import httpx

    if dest.exists() and not force:
        raise CliError("FILE_EXISTS", f"{dest} already exists. Pass --force to overwrite.")
    try:
        response = httpx.get(url, timeout=60.0, follow_redirects=True)
    except (httpx.ConnectError, httpx.TimeoutException) as exc:
        raise CliError("DOWNLOAD_FAILED", f"Could not download sample: {exc}") from exc
    if response.status_code >= 400:
        raise CliError(
            "DOWNLOAD_FAILED",
            f"Sample download failed (HTTP {response.status_code}). The presigned URL may have expired.",
        )
    _atomic_write(dest, response.content, force=force)
    return dest


def _play_audio(path: Path, json_on: bool) -> None:
    """Play ``path`` with the platform's audio player; warn (never fail) when none works.

    A missing player is not a failed command: the bytes are on disk and the caller was told
    where. Exiting non-zero here would also throw away the file the user just paid to fetch.
    """
    import shutil
    import subprocess
    import sys

    from onepin._cli.render import echo_warning

    if sys.platform == "darwin":
        candidates = [["afplay"], ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet"]]
    elif sys.platform == "win32":
        # ffplay and mpg123 first: the samples default to .mp3 and `Media.SoundPlayer` loads
        # WAV only, so the built-in player is the last resort rather than the choice.
        # The path is bound through `param($p)` rather than appended to the command text —
        # `powershell -Command "<text>"` parses trailing argv as *more command text* and
        # never populates `$args`, so appending it both fails to play and makes any `;` or
        # `$(...)` in the caller's --out path execute as PowerShell.
        candidates = [
            ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet"],
            ["mpg123", "-q"],
            [
                "powershell",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "param($p) (New-Object Media.SoundPlayer $p).PlaySync()",
            ],
        ]
    else:
        candidates = [["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet"], ["aplay"], ["mpg123", "-q"]]

    last_error: Optional[str] = None
    for command in candidates:
        if shutil.which(command[0]) is None:
            continue
        try:
            subprocess.run([*command, str(path)], check=True)
        except (subprocess.CalledProcessError, OSError) as exc:
            # Keep going: the list is ordered by preference, not by what can decode this
            # file. `aplay` handles WAV only, so an .mp3 has to reach `mpg123` behind it —
            # returning here would report "cannot play" on a machine that can.
            last_error = str(exc)
            continue
        return
    if last_error is not None:
        echo_warning(f"Could not play {path}: {last_error}")
    elif not json_on:
        echo_warning(f"No audio player found; the sample is at {path}.")


def _sample_label(row: dict[str, Any]) -> str:
    """Name / locale / model for one row, carrying the locale substitution when there was one.

    The model belongs in the label because the same voice sounds different across models, so
    a shortlist compared by ear is only reproducible if the row says which one was heard.
    """
    locale = row.get("locale") or "unknown locale"
    descriptor = f"{locale}, {row['model']}" if row.get("model") else locale
    label = f"{row.get('name') or row['voice_id']} ({descriptor})"
    if row.get("fallback"):
        # The caller asked for a locale they did not get; saying so is the whole point, and it
        # has to be said before the clip plays rather than after it is already misheard.
        label += " — no preview in the requested locale, using its default sample"
    return label


def _emit_samples(rows: list[dict[str, Any]], json_on: bool) -> None:
    if json_on:
        render_json(rows)
        return
    for row in rows:
        label = _sample_label(row)
        if row.get("path"):
            typer.echo(f"Wrote {label}: {row['path']}")
        else:
            typer.echo(f"{label}: {row['sample_url']}")


# === workflows runs download / download-node =============================================


def run_download(
    workflow_id: str = typer.Argument(..., help="Workflow UUID."),
    run_id: str = typer.Argument(..., help="Run UUID."),
    out: str = typer.Option(..., "--out", help="Destination file path (required)."),
    download_format: Optional[DownloadFormat] = typer.Option(
        None,
        "--format",
        help="zip (default): one audio file per line. single: the lines joined into one audio file "
        "per output (a bare WAV when the run has one output, else a ZIP of them). srt/vtt: "
        "subtitles timed to the joined audio.",
    ),
    force: bool = typer.Option(False, "--force", help="Overwrite an existing file."),
    json_output_local: bool = typer.Option(False, "--json", help="Emit JSON instead of text."),
) -> None:
    """Download a run's full export to ``--out`` (atomic write, refuses to clobber without --force)."""
    _download(workflow_id, run_id, None, out, force, json_output_local, download_format)


def run_download_node(
    workflow_id: str = typer.Argument(..., help="Workflow UUID."),
    run_id: str = typer.Argument(..., help="Run UUID."),
    node_id: str = typer.Argument(..., help="Node UUID."),
    out: str = typer.Option(..., "--out", help="Destination file path (required)."),
    force: bool = typer.Option(False, "--force", help="Overwrite an existing file."),
    json_output_local: bool = typer.Option(False, "--json", help="Emit JSON instead of text."),
) -> None:
    """Download a single node's output to ``--out`` (atomic write, refuses to clobber without --force)."""
    _download(workflow_id, run_id, node_id, out, force, json_output_local)


def _download(
    workflow_id: str,
    run_id: str,
    node_id: Optional[str],
    out: str,
    force: bool,
    json_output_local: bool,
    download_format: Optional[DownloadFormat] = None,
) -> None:
    import httpx

    json_on = output_json(json_output_local)
    dest = Path(out)
    with api_errors(json_on):
        # Early check for human UX (fast fail before network round-trip). The real
        # clobber guard is the atomic O_CREAT|O_EXCL reservation inside _atomic_write.
        if dest.exists() and not force:
            raise CliError("FILE_EXISTS", f"{out} already exists. Pass --force to overwrite.")

        client = get_client()
        if node_id is None:
            method = client.workflows.download_run
            extra = {"format": download_format.value} if download_format is not None else {}
            resp = method(workflow_id, run_id, **_maybe_workspace(method), **extra)
        else:
            method = client.workflows.download_run_node
            resp = method(workflow_id, run_id, node_id, **_maybe_workspace(method))
        data = getattr(resp, "data", resp)
        url = getattr(data, "url", None)
        if not url:
            raise CliError("DOWNLOAD_FAILED", "Server did not return a download URL.")

        try:
            response = httpx.get(url, timeout=60.0, follow_redirects=True)
        except (httpx.ConnectError, httpx.TimeoutException) as exc:
            raise CliError("DOWNLOAD_FAILED", f"Could not download: {exc}") from exc
        if response.status_code >= 400:
            raise CliError(
                "DOWNLOAD_FAILED",
                f"Download failed (HTTP {response.status_code}). The download URL may have expired.",
            )

        _atomic_write(dest, response.content, force=force)

        if json_on:
            render_json({"ok": True, "path": str(dest)})
        else:
            typer.echo(f"Wrote {len(response.content)} bytes to {dest}.")


def _atomic_write(dest: Path, content: bytes, *, force: bool) -> None:
    """Write ``content`` to ``dest`` atomically, refusing to clobber without --force.

    Delegates the TOCTOU-safe write idiom to :func:`onepin._cli._fsutil.atomic_write_bytes`
    and maps its builtin exceptions to this command's stable error codes.
    """
    from onepin._cli import _fsutil

    try:
        _fsutil.atomic_write_bytes(dest, content, force=force)
    except FileExistsError as exc:
        raise CliError("FILE_EXISTS", f"{dest} already exists. Pass --force to overwrite.") from exc
    except (FileNotFoundError, NotADirectoryError) as exc:
        raise CliError("DOWNLOAD_FAILED", f"Destination directory does not exist: {dest.parent}") from exc
    except OSError as exc:
        raise CliError("DOWNLOAD_FAILED", f"Could not write {dest}: {exc}") from exc


# === workflows definition-schema (pure local) ============================================


def definition_schema(
    json_output_local: bool = typer.Option(False, "--json", help="Emit JSON (default for this command)."),
) -> None:
    """Print the JSON Schema for a workflow definition (graph + execution).

    Use with ``workflows create --definition @file.json`` to author a valid definition.
    """
    from onepin.types import WorkflowDefinitionInput

    schema = WorkflowDefinitionInput.model_json_schema()
    render_json(schema)


# === voices similar-to-audio / measure-pace ==============================================

_AUDIO_FILE_HELP = (
    "Audio clip: a few seconds of clear speech, 5 MB at most (MP3, M4A/AAC, OGG, FLAC, WAV, WebM, MP4). "
    "The format is read from the file itself, not its extension."
)


def voices_similar_to_audio(
    file: str = typer.Option(..., "--file", help=_AUDIO_FILE_HELP),
    limit: Optional[int] = typer.Option(None, "--limit", help="How many voices to return (1-50)."),
    language: Optional[str] = typer.Option(
        None, "--language", help="Only voices that speak these locale(s), comma-separated (e.g. en-us,ko-kr)."
    ),
    json_output_local: bool = typer.Option(False, "--json", help="Emit JSON instead of a table."),
) -> None:
    """Find the catalog voices that sound most like a recording, ranked by similarity.

    ``voices similar`` starts from a voice already in the catalog; this starts from a clip of
    someone speaking. For a video, cut the audio first with ``voices clip-from-media``.
    """
    json_on = output_json(json_output_local)
    with api_errors(json_on):
        audio = Path(file).read_bytes()
        kwargs: dict[str, Any] = {}
        if limit is not None:
            kwargs["limit"] = limit
        languages = _split_commas(language)
        if languages:
            kwargs["language"] = languages
        client = get_client()
        resp = client.voices.find_voices_similar_to_audio(request=audio, **kwargs)
        rows = to_jsonable(getattr(resp, "data", resp))
        if json_on:
            render_json(rows)
            return
        render_table(rows if isinstance(rows, list) else [], ["id", "name", "provider", "similarity_score"])


def voices_measure_pace(
    file: str = typer.Option(..., "--file", help=_AUDIO_FILE_HELP),
    json_output_local: bool = typer.Option(False, "--json", help="Emit JSON instead of text."),
) -> None:
    """Measure how fast a clip is spoken, on the same scale as each voice's ``pace``.

    1.0 is the median catalog voice of the detected locale. An overall pace needs about 5 s of
    speech, and under 10 s it is approximate; only the first 30 s are measured.
    """
    from onepin._cli._dispatch import _render_keyvalue

    json_on = output_json(json_output_local)
    with api_errors(json_on):
        audio = Path(file).read_bytes()
        client = get_client()
        resp = client.voices.measure_audio_pace(request=audio)
        payload = to_jsonable(getattr(resp, "data", resp))
        if json_on:
            render_json(payload)
            return
        _render_keyvalue(payload)


# === dictionary import ===================================================================

_DICTIONARY_FIELDS = ("word", "locale", "ipa", "type", "description")


def dictionary_import(
    file: str = typer.Option(
        ...,
        "--file",
        help="A .csv with a header row (word, locale, and optionally ipa, type, description), "
        "or a .json array of objects with those keys.",
    ),
    json_output_local: bool = typer.Option(False, "--json", help="Emit JSON instead of text."),
) -> None:
    """Create many dictionary entries at once.

    A row that cannot be created -- a word the workspace already has in that locale, a repeat
    within the file, a locale this deployment does not serve -- is skipped and reported, not
    fatal. Re-running a partly fixed file therefore lands only what is still missing.
    """
    rows = _read_dictionary_rows(Path(file))
    json_on = output_json(json_output_local)
    with api_errors(json_on):
        from onepin.types import DictionaryCreate

        entries = [DictionaryCreate(**row) for row in rows]
        client = get_client()
        method = client.dictionary.bulk_create_dictionary_entries
        resp = method(entries=entries, **_maybe_workspace(method))
        payload = to_jsonable(getattr(resp, "data", resp))
        if json_on:
            render_json(payload)
            return
        created = payload.get("created") or [] if isinstance(payload, dict) else []
        skipped = payload.get("skipped") or [] if isinstance(payload, dict) else []
        typer.echo(f"Created {len(created)} entries; skipped {len(skipped)}.")
        for skip in skipped:
            # The API indexes the submitted list from 0; people count file entries from 1.
            number = int(skip.get("index", 0)) + 1
            typer.echo(f"  entry {number}: {skip.get('word')} ({skip.get('locale')}) -- {skip.get('reason')}")


def _read_dictionary_rows(path: Path) -> list[dict[str, str]]:
    """Parse ``--file`` into entry dicts, refusing anything that would be silently dropped.

    An unknown column is an error rather than ignored: a file that calls its IPA column
    ``pronunciation`` would otherwise import every word with no pronunciation at all.
    """
    try:
        # utf-8-sig: spreadsheet exports commonly start with a BOM, which would otherwise
        # become part of the first header name.
        text = path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise typer.BadParameter(f"--file: could not read {path}: {exc}") from exc

    records: list[dict[Any, Any]]
    if path.suffix.lower() == ".json":
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise typer.BadParameter(f"--file is not valid JSON: {exc}") from exc
        if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
            raise typer.BadParameter("--file JSON must be an array of objects.")
        records = data
    else:
        import csv
        import io

        records = list(csv.DictReader(io.StringIO(text)))

    rows: list[dict[str, str]] = []
    for number, record in enumerate(records, start=1):
        if None in record:
            raise typer.BadParameter(f"--file entry {number}: more cells than header columns.")
        unknown = sorted(str(key) for key in record if key not in _DICTIONARY_FIELDS)
        if unknown:
            raise typer.BadParameter(
                f"--file entry {number}: unknown field(s) {', '.join(unknown)}; "
                f"expected {', '.join(_DICTIONARY_FIELDS)}."
            )
        row = {key: str(value).strip() for key, value in record.items() if value is not None and str(value).strip()}
        missing = [key for key in ("word", "locale") if key not in row]
        if missing:
            raise typer.BadParameter(f"--file entry {number}: missing {' and '.join(missing)}.")
        rows.append(row)
    if not rows:
        raise typer.BadParameter("--file has no entries.")
    return rows


# === Shared helpers ======================================================================


def _split_commas(value: Optional[str]) -> list[str]:
    return [piece.strip() for piece in value.split(",") if piece.strip()] if value else []


def _run_scoped_kwargs(
    script: Optional[str],
    source_language: Optional[str],
    dictionary: Optional[DictionaryMode] = None,
    dictionary_entries: Optional[str] = None,
) -> dict[str, Any]:
    """Typed run-scoped overrides for ``runs.start`` / ``preview_run``, omitting what wasn't passed.

    ``workflows run`` and ``workflows preview-run`` share this so an estimate prices the exact
    body the run will send — two builders could drift, and a cost quoted from a different body
    than the one charged is precisely the failure these overrides exist to prevent.

    The SDK now accepts ``script_text`` / ``source_language`` as ``OMIT``-defaulted keyword args,
    so passing only the keys the user supplied yields the same wire body without the explicit
    ``"source_language": null`` the old wrapped-model path would have serialized.
    """
    kwargs: dict[str, Any] = {
        key: value
        for key, value in (("script_text", script), ("source_language", source_language))
        if value is not None
    }
    selection = _dictionary_selection(dictionary, dictionary_entries)
    if selection is not None:
        kwargs["dictionary"] = selection
    return kwargs


def _dictionary_selection(choice: Optional[DictionaryMode], entries: Optional[str]) -> Any:
    """Build the run's dictionary selection, or ``None`` to keep the workflow's saved settings.

    The server answers 422 for ids without ``selected`` and for ``selected`` without ids; both
    are caught here so the mistake costs a usage error rather than a round trip.
    """
    mode = choice.value if choice is not None else None
    entry_ids = [piece.strip() for piece in entries.split(",") if piece.strip()] if entries is not None else None
    if entry_ids is not None and not entry_ids:
        raise typer.BadParameter("--dictionary-entries must name at least one entry id.")
    if entry_ids is not None and mode is None:
        mode = "selected"
    if mode is None:
        return None
    if mode == "selected" and not entry_ids:
        raise typer.BadParameter("--dictionary selected requires --dictionary-entries.")
    if mode != "selected" and entry_ids:
        raise typer.BadParameter(f"--dictionary-entries only applies with --dictionary selected, not {mode}.")

    from onepin.types import RunDictionarySelectionIn

    return RunDictionarySelectionIn(mode=mode, entry_ids=entry_ids)


def _parse_outcome_rates(raw: Optional[str]) -> Optional[dict[str, Optional[float]]]:
    """Parse ``--max-outcome-rates`` (inline JSON or ``@path``) into ``{node_type: rate}``."""
    if raw is None:
        return None
    text = raw.strip()
    if text.startswith("@"):
        try:
            text = Path(text[1:]).read_text(encoding="utf-8")
        except OSError as exc:
            raise typer.BadParameter(f"--max-outcome-rates: could not read {text[1:]}: {exc}") from exc
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise typer.BadParameter(f"--max-outcome-rates is not valid JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise typer.BadParameter('--max-outcome-rates must be a JSON object, e.g. {"operator_generator": 0.5}.')
    rates: dict[str, Optional[float]] = {}
    for node_type, rate in payload.items():
        # bool is an int subclass; `true` as a rate is a typo, not 1 credit.
        if rate is not None and (isinstance(rate, bool) or not isinstance(rate, (int, float))):
            raise typer.BadParameter(f"--max-outcome-rates: rate for {node_type!r} must be a number or null.")
        rates[node_type] = None if rate is None else float(rate)
    return rates


def _maybe_workspace(method: Any) -> dict[str, Any]:
    """Return ``{"workspace_id": ...}`` only if the SDK method accepts it and the flag is set.

    Reuses the dispatcher's ``_accepts_workspace_kwarg`` so there is a single rule for
    distinguishing the scoping keyword-only ``workspace_id`` from a positional path param.
    """
    from onepin._cli import _state
    from onepin._cli._dispatch import _accepts_workspace_kwarg

    workspace = _state.root_options.get("workspace")
    if not workspace:
        return {}
    if _accepts_workspace_kwarg(method):
        return {"workspace_id": workspace}
    return {}

# Onepin CLI reference

`onepin schema` (JSON manifest of every command: `path`, `args`, `options`, `destructive`) is the
**authoritative** source — when this file and `schema` disagree, trust `schema`. This file is a
durable map of the groups and the non-obvious recipes; it is not a per-flag mirror.

## `--json` placement

Put `--json` **immediately after `onepin`**: `onepin --json workflows list`. The global position
works for every command. A trailing `--json` works for the resource commands but **fails on the
hand-written ones** (`whoami`, `login`, `logout`) with "No such option" — so always use the global
position.

## Global flags (before the subcommand)

`--api-key` (env `ONEPIN_API_KEY`) · `--base-url` (env `ONEPIN_BASE_URL`) · `--workspace` (env
`ONEPIN_WORKSPACE_ID`) · `--json` · `--no-color` · `-v/--verbose` · `--debug` · `--version`.

## Command groups

| Group | What it covers |
|-------|----------------|
| `workflows` | CRUD + `run`, `preview-run`, `duplicate`, `set-voice`, `definition-schema`, `uploads`, `facets`, `markdown`, `dictionary-exclusions`, `set-dictionary-exclusions`; subgroup `runs` |
| `workflows runs` | `list`, `show`, `status`, `steps`, `overview`, `data`, `summary`, `cancel`, `download`, `download-node`, `facets`, `audio-url`, `redo-line-estimate`, `redo-line` (spends credits: quote the estimate first) |
| `templates` | `list`, `show`, `create`, `update`, `delete`, `clone`, `favorite`, `unfavorite` |
| `voices` | `list`, `facets`, `show`, `similar`, `recommend`, `similar-to-audio --file`, `measure-pace --file`, `clip-from-media`, `sample`, `favorite`, `unfavorite` |
| `uploads` | `create` (presigned S3), `confirm`, `delete`, `playback`, `transcribe-estimate`, `transcribe --max-credits` |
| `workspace` | `list`, `show`, `create`, `update`, `delete`, `settings`, `credits`, `plan`, `subscription`, `slug-available`; subgroup `members` |
| `workspace members` | `list`, `invite`, `set-role`, `remove`, `accept`, `invite-role`, `revoke-invite` |
| `usage` | `summary`, `by-language`, `activity` (`--range 30d/60d/90d`) |
| `nodes` | `list`, `show <node_type>` (workflow node types + runtime options) |
| `dictionary` | pronunciation entries: `list`, `search`, `languages`, `create`, `update`, `delete`, `import --file` (CSV/JSON), `suggest`, `preview`, `recognize`, `scan --script` |
| `account` | `credits`, `plan`, `templates`, `notifications`, `set-timezone` |
| `auth` | `login`, `logout`, `whoami` |
| `skill` | `install`, `path`, `uninstall` — manage this skill's own files (Claude Code, Cursor, Codex, Gemini, Copilot) |
| `schema` | the JSON manifest (the contract) |

## Destructive commands (need `--yes`; confirm with the user first)

`workflows delete` · `workflows runs cancel` · `templates delete` · `uploads delete` · `dictionary delete` ·
`workspace delete` · `workspace members remove` · `workspace members revoke-invite` ·
`skill uninstall` (local files only — reversible with `skill install`).
Under `--json` without `--yes` they return `CONFIRMATION_REQUIRED` — that
means stop and ask, not retry. `templates unfavorite` / `voices unfavorite` are *not* destructive.

## Recipe: build a workflow definition

```bash
onepin --json nodes list                       # 1. discover node types
onepin --json nodes show <node_type>           # 2. inspect a node's ports/options
onepin workflows definition-schema             # 3. the JSON Schema a definition must satisfy
#    ...or copy a known-good definition from an existing workflow/template:
onepin --json workflows show <workflow_id>
onepin --json templates show <template_id>
onepin --json workflows create --name "My workflow" --definition @workflow.json   # 4. create
```

`--definition` accepts inline JSON or `@path/to/file.json`. Same flag on `workflows update`,
`templates create`, `templates update`.

**Check for an existing one before you author** (see *Reuse before you build* in SKILL.md). The
duplicate test is deliberately narrow and exact — the same normalized name, or an identical language
set *and* an identical node-type multiset — because a near-miss reported as a duplicate trains
everyone to ignore the check. Offer the candidates *and* "build a new one" as one question; the
choice is the user's. If `workflows list` / `templates list` fails (a write-only key gets
`FORBIDDEN`), report that the check could not run rather than that nothing similar exists.

## Nodes: ask the catalog, don't read a table

Node knowledge comes from the API, not from a table in this file. Copies rot: the labels here were
wrong within a week of being written (`Phoneme Injector` is now `Phonemizer`), the catalog is edited
by staff without a deploy, and it is gated per workspace plan — so a frozen table can be wrong in a
way that is invisible until a graph is rejected. Three calls answer different halves of the
question:

```bash
# the whole catalog, one row per node
onepin --json nodes list \
  | jq -r '.[] | [.node_type, (.display_name + (if .beta then " (beta)" else "" end)),
                  (if (.outputs|length) == 0 then "-" else (.outputs|map(.name)|join("/")) end),
                  ((.config_schema // {}) | keys | join(","))] | @tsv' \
  | column -t -s$'\t'

# one node's config keys, with defaults, ranges and enums
onepin --json nodes list | jq '.[] | select(.node_type == "validator_error_rate") | .config_schema'
```

**1. `nodes list`** — per node: `node_type`, `display_name`, `description`, `version`, `beta`, the
`inputs` / `outputs` port names, `input_schema` (including the locale enum the generator accepts) and
`config_schema`. Note `config_schema` is a bare `name → schema` map, *not* a JSON-Schema object with
a `properties` key. **Never author with a slug `nodes list` did not return** — it may exist in the
enum and still be unavailable to this workspace.

**2. `workflows definition-schema`** — how nodes are *wired*, which `nodes list` says nothing about:
`graph.nodes[]` (`id`, `type`, `position`, `config`, `config_version`, `name`) and `graph.edges[]`
(`id`, `source`, `sourcePort`, `target`, `targetPort`, all required). The port names in an edge are
the ones `nodes list` gave you — `lines` for the line-carrying ports, `pass` / `fail` on validators.

**3. `nodes show <node_type>`** — adds `category` and `options`, the runtime side of a node. The
options are **hrefs, not inline data** (`{"kind": "href", "target": "/api/v1/voices", ...}`), and the
useful part is each href's `properties`: for `operator_generator` that is the complete set of valid
filter values — the locales, the providers, and the models, each with a display name. That is the
authoritative answer to "which model can I put in a `voice_map`". Follow the `voices` href with
`onepin voices list`; the `providers` href (`/api/v1/providers`) has no CLI command, but a voice
row's `supported_models` covers the same ground.

One caveat on when you can call it: the *endpoint* needs no valid credential, but the *CLI* refuses
to run any command without one, so `nodes list` works with an expired or even nonsense key but not
with no key at all.

### What the catalog does not tell you

- **Where a voice lives, and how to fill it in.** `operator_generator.config.voice_map` is a map of
  locale → list of `VoiceAssignment` (required: `voice_id`, `provider`, `model`; optional:
  `catalog_voice_id`, `voice_name`, `provider_config`, `canonical_controls`). Every field comes from
  a `voices list` row — take it from a `--language <locale> --buildable` row, since this map is
  what every future run reads — and the two id fields are **not** interchangeable:

  | `VoiceAssignment` | `voices list` row |
  |---|---|
  | `voice_id` | `provider_voice_id` (the provider's own id, e.g. `"vdaeseong"`) |
  | `catalog_voice_id` | `id` (the catalog UUID) |
  | `provider` | `provider` |
  | `model` | one of `supported_models` — check `model_capabilities[]` lists the locale you are wiring |
  | `voice_name` | `name` (display only) |

  `workflows set-voice <id> --locale <locale> --voice <catalog_voice_id>` writes one entry of that
  map for you — it resolves both id fields from the catalog row, refuses a voice or model that does
  not cover the locale, refuses to guess between two generators (`--node-id`), and prints the
  assignment it replaced. Reach for `workflows update --definition` only for what it cannot express.
  There is no `--voice` on `workflows run`, so there is no run-scoped way to swap a voice: either
  path is permanent, and `workflows duplicate --name` first if the original must survive. Both need
  the user's yes (SKILL.md → *Changing a voice is not run-scoped*).
- **That validator defaults are not uniform.** They differ per validator and are clamped to
  different ranges, so read the `threshold` default from `config_schema` and quote *that* number to
  the user rather than saying "the default".
- **What the pass/fail pins are for.** Validators expose two outputs; the routing rules are below.

## Designing a workflow

A workflow is a directed graph. Use `onepin nodes list` for the authoritative slugs and ports; the
shape below is the design contract.

**Overall shape:** one or more **Sources** → **Processing** → **Generator(s)** → **Validator(s)** →
one or more **Sinks**. A graph can have **multiple** sources, processors, generators, and sinks — it
is not a single linear chain.

**Which of these to build is a question for the user, not a default you pick** — SKILL.md →
*Designing a new workflow (ask what goes in it)* is the gate: validators, operators and output,
asked before `create`, with a recommendation leading.

**Example topologies (simple → robust):**
- **Minimal:** `source → generator → sink` — and note what this is: nothing checks the audio, so
  whatever the first take says is what ships. Only on a user who was told that and chose it.
- **+ accuracy:** `source → normalizer → generator → sink`.
- **Higher accuracy:** `source → normalizer → multiple generators → multiple validators → sink(s)`.
- **Fan-out:** a single source can feed several branches at once — e.g. `source → normalizer →
  generator` **and** the same source straight into a second `generator`, with both branches
  converging on sinks.

**Processor ordering:** the **Normalizer** typically runs *before* a generator (normalize text → then
TTS).

**Validators:**
- Can be wired **in series** (chained checks) or **in parallel** (independent checks on the same audio).
- Each exposes **pass / fail pins** plus a retry counter (a `threshold` — commonly 85, but read the
  real per-validator default from `nodes list` — and a `max_retries` guard).
- A **fail pin** can route back to the *same* generator (regenerate) **or** forward to a *different /
  new* generator — failed items don't have to return to where they came from.

**After validation:**
- Most often validator results flow into a **Sink**.
- But results may also feed **another set of generators** for a further pass — validation is not
  necessarily terminal.

**Sinks:**
- A workflow can have **multiple** sinks.
- **Export** (`sink_preview`) is the default sink. If the user does **not** want results stored in
  Onepin and instead wants them in a **local directory**, run the workflow then pull outputs down with
  `onepin workflows runs download <workflow_id> <run_id> --out <path>` (and `runs data` for rows).

**Always discover first:** `nodes list` → `nodes show <slug>` → `definition-schema` before authoring.
Never invent slugs or ports.

## Recipe: upload a file and attach it

```bash
onepin --json uploads create --file script.txt --category script   # uploads via presigned S3, prints an id
onepin --json uploads confirm <upload_id> --workflow-id <workflow_id>
```

## Recipe: run and collect outputs

```bash
onepin --json workflows preview-run <workflow_id> --script "<text>"     # estimate cost (no run)
onepin --json workflows run <workflow_id> --watch --timeout 300         # run + wait (billable)
onepin --json workflows runs data <workflow_id> <run_id>                # output rows
onepin workflows runs download <workflow_id> <run_id> --out export.zip  # full export (atomic; --force to overwrite)
onepin workflows runs download-node <workflow_id> <run_id> <node_id> --out node.zip   # one node's output
```

`workflows run` is **not** `--yes`-gated even though it spends credits — confirm with the user
first, every time, by the procedure in SKILL.md → *Running a workflow*. `preview-run` returns
`min_credits` / `expected_credits` / `max_credits` per node, and takes the same
`--script` / `--source-language` as `run` — pass them, or you price the saved definition instead of
the run being charged (and an unfilled script node priced without `--script` returns
`VALIDATION_ERROR`, since there is no text to count). If it still fails, **make `preview-run` work
rather than estimating around it**: pass the real `--script`, or — when the text has to live in the
workflow, as with an upload-backed source — save it there (`uploads confirm --workflow-id`, or
`workflows update --definition`, a workflow edit with its own yes) and price again. A past run's
`credits` on `onepin --json workflows runs list <workflow_id>` is context for what this workflow
charged before, not a price for this run. No number means no run.

**Never turn a character count into a credit figure.** Billing is per-unit and the unit differs per
node — `character` for the text nodes, `byte` for a TTS model priced in UTF-8 bytes, `word` for the
pronunciation corrector — each unit carries its own rate, every extra locale adds its own, and a
settled run carries a per-run 1-credit floor. Nothing survives that as a per-character rule of
thumb: the API's own pricing guide (`templates estimate`, SDK-only — no CLI command) is expressed in
credits per `unit_chars` **input characters, default 1,000**, and one measured run billed 1 credit
for ~107 characters. Quoted only to show how far a per-character guess lands from the truth — not as
a rate to reuse. Credits are read from `preview-run`'s `expected_credits`, a run record's `credits`
field, or the change in `current_balance`; a run's `token_cost` is a *unit* count, not credits.

`workflows run` also takes **run-scoped script inputs**: `--script "<text>"` replaces the saved
script for that one run (the workflow is not modified), and `--source-language <bcp-47>` (e.g.
`en-us`) declares the language of that text when it differs from the saved one. Use this for
one-off lines instead of `workflows update`. `preview-run` accepts the identical pair and sends a
byte-identical body, so an estimate taken with the same flags prices the run that will be charged. Which of the two you are doing is one of the four
things the run confirmation has to state. Note what is *not* on that list: there is no `--voice`, so
a voice swap is always an edit to the saved definition, never a property of one run.

## Recipe: diagnose a run

```bash
onepin --json workflows runs status <workflow_id> <run_id>     # terminal state only (cheap poll)
onepin --json workflows runs overview <workflow_id> <run_id>   # per-node rollup
onepin --json workflows runs steps <workflow_id> <run_id>      # steps; lightweight by default
onepin --json workflows runs steps <workflow_id> <run_id> --node-id <node_id> --include-result
```

`runs steps` returns **lightweight** step records unless `--include-result` is passed; `--node-type`
and `--node-id` filter and can be combined. Fetch the rollup first, then pull full results only for
the node that actually failed — `--include-result` across every step of a large run is a lot of
payload for nothing. `runs summary <workflow_id> --from <iso> --to <iso>` aggregates *across* runs.

## Audio surfaces

| What you want | Command | Field that carries it |
|---|---|---|
| a voice's sample **in a given language** | `voices list --language <code> [--search "<description>"]` | `language_sample_url` (+ `language_sample_locale` — the region actually served) |
| a voice's default sample | `voices list` · `voices show <voice_id>` | `sample_url` — does **not** follow `--language`, so it may be another language |
| a **fresh, playable** sample for one or many voices | `voices sample <id>... --language <code> --play` (or `[--out-dir DIR]`, or neither) | `sample_url` per row, minted on the call (so never expired), plus the `locale` and `model` actually served; `--play` prints `Playing i/N <name> (<locale>, <model>)` before each clip. On a row that fell back to the voice's default clip — and on any call without `--language` — the served locale is not reported by the API, so the row says `unknown locale` and `fallback` is `true`: say so rather than naming a language you were not told |
| a run's **per-line** audio | `workflows runs data <workflow_id> <run_id>` | `rows[].cards[].audio.playback_url` |
| files on disk | `workflows runs download` · `runs download-node` | the written file |

Every URL here is presigned and expires in about an hour — re-run the command to re-sign rather
than caching it. Read the statuses before claiming delivery: `audio.status` is `available` /
`not_ready` / `unsupported` / `unavailable`, and a `playback_url` is only expected on `available`
(treat a missing one as a line the user did not get, whatever the status says);
`card.status` is `delivered` / `generated` / `not_delivered` / `dropped`; envelope-level
`partial.status` (with `reason`, `source`) and `dropped_truncated` mean the page is incomplete.
Cards the validator rejected outright are **not in the default response** — pass
`workflows runs data … --include-dropped` to see them. Without it a rejected line is simply
absent, which reads as a shorter script rather than as output the user did not get.

`voices sample` is `client.voices.preview` per voice, with the per-locale 404 handled: that status
means *no preview recorded in that locale*, not a voice that cannot speak it (`supported_languages`
is the ability claim, `preview_locales` is what the endpoint will serve), so the command degrades to
the voice's own `sample_url` and flags the row as a fallback. `--out`/`--out-dir` write atomically
and refuse to clobber without `--force`, like `runs download`.

**Not on the CLI:** `client.workflows.get_run_audio_url(workflow_id, run_id, audio_id)` has no
`onepin` command — use the table above instead of inventing a flag.

## Recipe: shortlist a voice

Let the server narrow it; don't page the catalog (SKILL.md → *Let the server pick the shortlist*).

```bash
# What is even available in this locale? (values + match counts, per dimension)
onepin --json voices facets --language ko-kr

onepin --json voices list --language ko-kr --buildable --gender female --category narration \
  --search "calm, warm audiobook narrator" --limit 10 \
  | jq -r '.[] | [.name, .provider, (.age // "-"), (.category // "-"), .language_sample_url] | @tsv'
```

`--search` is a relevance-ranked query over meaning plus name/tags/descriptor, so pass the user's
own words rather than guessing a name. Put every axis you know into the request — `--gender`,
`--age`, `--category`, `--accent`, `--source`, `--provider`, `--model` all filter server-side, so
there is no reason to pull rows you could have excluded. Only `tags`, `description` and
`uses_count` have no flag; refine on those *after* the server has narrowed, and say so, because it
only reorders the page you were given. Nothing matched? Re-run `voices facets` with the same
filters to see which axis is at zero, then drop `--search` first and the rest one at a time. Then
audition: `language_sample_url` is the clip in the locale you asked for, and
`voices similar <voice_id> --language <code>` is the server-side "more like this one".

`--buildable` is the axis that is not about taste: it drops voices this API cannot synthesize for
`--language` right now (quality floors, an enabled and routable provider/model, a billable rate).
It **requires `--language`** and the CLI refuses the pair without one — exit `2`, nothing sent.
Repeating `--language` asks for buildable in *at least one* of the locales, each judged whole.
Three things it does not do: it does not apply to `voices facets` (those chip counts stay ungated
and can exceed a gated page), it does not exclude a provider whose outage is transient (so a
buildable voice can still fail a run), and it is not a durable property — re-ask rather than
reusing an earlier answer. Zero rows under it means zero *buildable*, not an empty locale:
`pagination.total` is narrowed too, so re-run without the flag before telling anyone the locale is
empty. The CLI writes that distinction to stderr; stdout stays the bare array.

## Recipe: hand over a run's audio

```bash
onepin --json workflows runs data <workflow_id> <run_id> \
  | jq -r '.rows[].cards[]
           | select(.audio.status == "available")
           | [.line_index, .locale_code, .voice.display_name, .audio.playback_url] | @tsv'
```

Announce what is about to play, then play the run — in `line_index` order, without stopping to ask
between lines:

```bash
onepin --json workflows runs data <workflow_id> <run_id> \
  | jq -r '.rows[].cards[]
           | select(.audio.status == "available")
           | [.line_index, .audio.playback_url] | @tsv' \
  | sort -n \
  | while IFS=$'\t' read -r idx url; do
      announce "line $idx"; play "$url"   # SKILL.md > Audio: the player this machine actually has
    done
```

Only when there is no audio device does this become links — `[▶ Line <line_index>](<playback_url>)`,
one per line, never the bare URL. Downloading the clips and pointing the user at the folder is not
the third option; it is the run undelivered.

Cards also carry `validations[]` and `retry_count`, so a line that passed on a retry can be reported
as such. A card with no `playback_url`, or a `dropped` / `rejected` card, is a line the user did not
get — say so rather than letting a short list read as the whole run.

## Filters & pagination

List commands take `--limit` (default 50, **max ~100** — larger values return `422`), `--search`,
and where shown `--sort`/`--order`/`--status`/`--category`. `workflows list`, `workflows runs list`,
`templates list`, `voices list`, `workflows uploads`, `workspace list` and `workflows runs data`
also take `--offset`, so a set larger than one page is walked by stepping `--offset` **by the
`--limit` you passed** — `--limit 100 --offset 100`, `--limit 100 --offset 200`, … A stride wider
than the page skips the rows in between, silently. (`usage activity` pages with `--cursor` instead;
`nodes list` and `workspace members list` are unpaged.)

Text output says where the page sits, in one of three ways:

- `workflows list`, `workflows runs list` and `voices list` report the match count —
  `Showing X of N`, where `N` is how many matched and the remainder already accounts for
  `--offset`. Page until it says no more.
- `workflows uploads`, `workspace list` and `templates list` do not compute a total; a full page
  ends with `Showing X rows — a full page, so there may be more`, and only `--offset` settles it.
- `workflows runs data` is not a pager at all and prints no footer, so a full page is the only
  hint that more may exist.

`--json` returns the rows alone in every case.

**Every filter is evaluated server-side.** The CLI forwards them as query parameters and renders
what comes back, so filtering is the only thing that makes a list mean anything. Under `--json` the
payload is the rows alone, with no total — a short JSON list is "what this page held", never "this
is all there is".

**`voices list --search` is the one that is easy to underestimate.** It is not a substring match:
the server matches the query against a voice's meaning as well as its name, tags and descriptor,
and returns the result relevance-ranked — so a phrase like `"warm, unhurried documentary narrator"`
is a better query than a guessed name, and `--sort`/`--order` are ignored while it is ranking. See
SKILL.md → *Let the server pick the shortlist*.

**`voices facets` is the discovery call for the rest of the filters.** `voices list` filters on
`--gender` / `--age` / `--category` / `--accent` / `--source` / `--provider` / `--model` /
`--language`, and `facets` returns which values of each actually exist plus a match count for each,
under whatever filters you already passed. Counts are context-aware — each dimension applies every
*other* active filter but not its own selection — so it doubles as "which axis is the one making
this empty?". The `value` it returns is exactly what `voices list` accepts.

`voices list --language` accepts only specific codes (e.g. `en-us`, `en-gb`, `en`); unsupported
codes (e.g. `en-au`) return `422`, even when voices report them in `supported_languages`. Passing it
also fills `language_sample_url` / `language_sample_locale` on every row it has a clip for.

## Errors

`--json` failures print `{"error":{"code","message"}}` to **stderr** with a non-zero exit; success
data goes to stdout. Key off the exit code (0 → stdout, non-zero → stderr envelope). Common codes:
`NOT_LOGGED_IN`, `INVALID_API_KEY`, `NOT_FOUND`, `VALIDATION_ERROR`, `FORBIDDEN`, `RATE_LIMITED`,
`CONFIRMATION_REQUIRED`.

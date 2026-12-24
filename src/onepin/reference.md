# Reference
## auth
<details><summary><code>client.auth.<a href="src/onepin/auth/client.py">whoami</a>() -> ApiResponseAuthWhoamiOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Return the resolved authentication context for the current credential.

Useful for verifying that a Bearer JWT or API key is valid and discovering
which workspace and permission scopes it grants — call this first when
debugging authentication issues or bootstrapping an SDK integration.

The `auth_kind` field indicates whether the credential is a session token
(`clerk`) or a programmatic key (`api_key`). For API keys, `workspace_id`
and `api_key_id` are always populated; for session tokens, `workspace_id`
reflects the `X-Workspace-Id` header value (if present) and `api_key_id`
is `null`. The `scopes` list is sorted and deduplicated.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.auth.whoami()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## dictionary
<details><summary><code>client.dictionary.<a href="src/onepin/dictionary/client.py">list_dictionary_entries</a>(...) -> ApiCountedListResponseDictionaryOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

List dictionary entries in the current workspace, in one locale or across all of them.

Returns a paginated list of entries, sorted and paged over everything the
filters match. `?locale=` is optional and repeatable: omit it for every
locale this workspace has entries in, pass it once for one locale, or repeat
it to OR several (`?locale=en-us&locale=ko-kr`). `?type=` narrows to
categories the same way. `pagination.total` is how many entries the filters
matched, ignoring `offset`/`limit`.

Because sorting and paging are applied after the locale filter, omitting
`?locale=` is what makes "most recently added in this workspace" and an A–Z
list that spans languages possible — per-locale calls can only sort inside a
locale. Use `GET /dictionary/search` when you need to match by word text, and
`GET /dictionary/languages` for the locales that have entries, with counts,
to build a filter control.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.dictionary.list_dictionary_entries()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**type:** `typing.Optional[typing.List[str]]` — Filter by one or more categories, matched exactly. Repeat to OR: `?type=brand&type=person`. Omit to return every entry, categorised or not; a blank `?type=` reads the same way, as no category preference. Selects only categorised entries — there is no value that matches an entry with no category.
    
</dd>
</dl>

<dl>
<dd>

**sort:** `typing.Optional[ListDictionaryEntriesApiV1DictionaryGetRequestSort]` — Field to sort by. `uses_count` is retained for compatibility but is never incremented — no runtime path consumes dictionary entries today.
    
</dd>
</dl>

<dl>
<dd>

**order:** `typing.Optional[ListDictionaryEntriesApiV1DictionaryGetRequestOrder]` — Sort direction.
    
</dd>
</dl>

<dl>
<dd>

**offset:** `typing.Optional[int]` — Zero-based pagination offset.
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Page size (max 50).
    
</dd>
</dl>

<dl>
<dd>

**locale:** `typing.Optional[typing.List[ListDictionaryEntriesApiV1DictionaryGetRequestLocaleItem]]` — Repeat for OR, e.g. ?locale=en-us&locale=ko-kr. Omit for every locale.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.dictionary.<a href="src/onepin/dictionary/client.py">create_dictionary_entry</a>(...) -> ApiResponseDictionaryOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Create a pronunciation dictionary entry in the current workspace.

Dictionary entries record how words should be pronounced that the synthesis
pipeline would otherwise handle incorrectly — brand names, acronyms,
technical terms, proper nouns, and foreign loanwords. An entry is a `word`
in one BCP-47 `locale`, its pronunciation in `ipa`, an optional free-text
category in `type`, and an optional `description`.

`ipa` is stored exactly as given and is never generated on save: get
candidates from `POST /dictionary/suggestions`, hear them with
`POST /dictionary/preview`, and save the one a person confirms. An entry
saved without `ipa` keeps it `null`.

**Applied when a workflow runs — if the workflow has a Pronunciation
check.** The dictionary is read by the phoneme injector, which exists only
to feed that check, so a workflow without one applies no entry however full
the dictionary is (`POST /dictionary/scan` answers this per workflow).
Where the check is present, the injector looks every word of the script up
in this dictionary and offers the entry's `ipa` as the workspace's own
answer, which outranks the built-in pronunciation reference: the pronunciation check grades against it, and a line
regenerated after a failed check is synthesised with it. An entry is used
because its word appears in the script, so nothing else has to be
configured. Two things are not applied: an entry with no `ipa`, and an
entry whose locale the injector does not cover (Korean, Japanese,
Chinese) — both are still stored, listed and previewable. A workflow can
opt out of the dictionary entirely with the injector's
`workspace_dictionary` setting, refuse individual entries with
`PUT /workflows/{id}/dictionary/exclusions`, and one run can narrow or
disable the selection with the `dictionary` body on
`POST /workflows/{id}/runs`.

Returns 409 if a `(word, locale)` pair already exists in the workspace, and
422 naming the replacement if the body still carries a field removed in
2026-10 (`language`, `method`, `pronunciation`, `upload_id`). Requires
`editor` workspace role and the `dictionary:write` scope.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.dictionary.create_dictionary_entry(
    word="word",
    locale="locale",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**request:** `DictionaryCreate` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.dictionary.<a href="src/onepin/dictionary/client.py">search_dictionary_entries</a>(...) -> ApiListResponseDictionaryOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Search dictionary entries by word text across one or more locales.

Performs a case-insensitive substring match on the `word` field. Optionally
narrow to one or more BCP-47 locales by repeating `?locale=` (OR logic).
Omitting `locale` searches across all locales in the workspace.

Use `GET /dictionary` when you want the entry list itself — it takes the same
optional, repeatable `?locale=` and returns a `pagination.total`; use this
endpoint when you need to match by word text, as the user types a query.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.dictionary.search_dictionary_entries(
    search="search",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**search:** `str` — Substring to match against the `word` field (case-insensitive).
    
</dd>
</dl>

<dl>
<dd>

**sort:** `typing.Optional[SearchDictionaryEntriesApiV1DictionarySearchGetRequestSort]` — Field to sort by.
    
</dd>
</dl>

<dl>
<dd>

**order:** `typing.Optional[SearchDictionaryEntriesApiV1DictionarySearchGetRequestOrder]` — Sort direction.
    
</dd>
</dl>

<dl>
<dd>

**offset:** `typing.Optional[int]` — Zero-based pagination offset.
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Page size (max 50).
    
</dd>
</dl>

<dl>
<dd>

**locale:** `typing.Optional[typing.List[SearchDictionaryEntriesApiV1DictionarySearchGetRequestLocaleItem]]` — Repeat for OR, e.g. ?locale=en-us&locale=ko-kr. Omit for every locale.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.dictionary.<a href="src/onepin/dictionary/client.py">list_dictionary_languages</a>(...) -> ApiResponseListDictionaryLanguageOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Return all locales that have at least one dictionary entry, with entry counts.

Results are ordered by entry count descending, then BCP-47 locale code
ascending. Use this endpoint to populate a locale filter control for
`GET /dictionary?locale=`, rather than hard-coding the supported locale list
in your client. It is not a prerequisite for listing: `GET /dictionary` with
no `?locale=` already returns every locale's entries as one sorted page.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.dictionary.list_dictionary_languages()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.dictionary.<a href="src/onepin/dictionary/client.py">suggest_pronunciations</a>(...) -> ApiResponsePronunciationSuggestionsOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Suggest IPA pronunciations for a word, for a person to choose between.

Returns several candidate readings of `word` in `locale`. Each one perturbs
the spelling a deliberate way, so the candidates disagree on purpose:
rule-based standard pronunciation (`ko-kr`, `ja-jp`, `zh-cn`), other accents of
the same language, numbers and initials read another way, a silent final -e
said aloud, the stress moved, and other languages' readings. A candidate is a
draft, not an answer. Play it with `POST /dictionary/preview` and save the one
a person confirms as the entry's `ipa`. Nothing is saved by this call.

Every candidate here is worked out from the spelling. To get the reading heard
in a recording of someone saying the word, post the recording's `upload_id` to
`POST /dictionary/recognitions` — that call takes no `word` and no `locale`,
because the recognizer is given the audio and nothing else.

The list is not ranked and carries no confidence score. Identical readings
appear once. The same input always returns the same candidates. Returns 422
for a locale with no pronunciation engine. Requires the `dictionary:read` scope.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.dictionary.suggest_pronunciations(
    word="word",
    locale="locale",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**word:** `str` — The word or phrase to suggest pronunciations for, as it appears in a script.
    
</dd>
</dl>

<dl>
<dd>

**locale:** `str` — BCP-47 locale of the word (e.g. `ko-kr`, `en-us`). Case-insensitive. Supported: `en-us`, `en-gb`, `de-de`, `fr-fr`, `es-es`, `es-mx`, `it-it`, `pt-pt`, `pt-br`, `ko-kr`, `ja-jp`, `zh-cn`; any other locale returns 422.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.dictionary.<a href="src/onepin/dictionary/client.py">recognize_pronunciation</a>(...) -> ApiResponsePronunciationRecognitionOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Read a recording of someone saying a word back as IPA, for a person to choose between.

Takes the `upload_id` of a staged `dictionary` upload and returns what the phoneme
recognizer heard in it, most probable first, every candidate `source` `recording`.
A reading is a draft: a word said alone comes out measurably unreliable, so several
come back with the best first and a person picks one by ear. Play one with
`POST /dictionary/preview` and save the one they confirm as the entry's `ipa`.
Nothing is saved by this call.

**No `word` and no `locale`.** The recognizer is handed the audio and nothing else —
it reads phonemes, it does not identify which word was said — so neither would change
its answer, and a recording in a locale the spelling engines cannot read is still read
here. `POST /dictionary/suggestions` is the other half: candidates worked out from a
word's spelling, which is where `word` and `locale` belong.

A recording made in the browser and an audio file the person already has are read the
same way: both are a staged `dictionary` upload (mp3, wav, m4a, ogg or webm, at most
30 seconds of audio).

The recording is input for this one reading and nothing else: it is deleted once read,
and also once the recognizer refuses the clip itself. A refusal is a 422 whose
`details[0].reason` says why — `undecodable` (not audio), `too_long` (over 30
seconds) or `too_short` — and whose message says what to upload instead. A transient
fault answers 503 and keeps it, so the same `upload_id` can be sent again after
`Retry-After`. Reading is bounded per user
(`DICTIONARY_RECORDING_MAX_PER_MIN`, 429 past it) and costs no credits. Requires the
`dictionary:read` scope.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.dictionary.recognize_pronunciation(
    upload_id="upload_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**upload_id:** `str` — A staged upload (category `dictionary`, not yet confirmed) holding the recording. The recording is used for nothing else and is deleted once read; after a retryable 503 it is kept so the same `upload_id` can be sent again.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.dictionary.<a href="src/onepin/dictionary/client.py">read_pronunciations</a>(...) -> ApiResponsePronunciationReadingsOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Read a run of letters someone selected inside a pronunciation field.

`POST /dictionary/suggestions` answers a question about a whole word. This
answers one about a FRAGMENT being typed: `nye kee` where IPA belongs is
ambiguous between a respelling, an initialism to spell out, and a spelling for
the voice's own letter-to-sound rules, so all three are offered and the chosen
IPA replaces the letters it was about.

Readings that agree on the IPA collapse to one row, and a reading espeak-ng
answered by switching languages is dropped — it is a reading of someone else's
word. The fragment's own script picks the voice, so Latin letters in a `ko-kr`
entry are read as Latin and the label says whose rules were used. A respelling
is an English reader's convention and is offered for Latin script only.

Nothing is saved. Play a reading with `POST /dictionary/preview`. Returns 422
for a locale with no pronunciation engine. Requires the `dictionary:read` scope.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.dictionary.read_pronunciations(
    text="text",
    locale="locale",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**text:** `str` — The selected letters to read. At least two: one letter has no syllable to stress and no digraph to resolve, so every reading of it is the same.
    
</dd>
</dl>

<dl>
<dd>

**locale:** `str` — BCP-47 locale of the entry the fragment belongs to. Case-insensitive. Same supported set as `POST /dictionary/suggestions`; any other locale returns 422. The fragment's own script still decides which voice reads it, so Latin letters in a `ko-kr` entry are read as Latin.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**word:** `typing.Optional[str]` — The whole word the fragment belongs to, when the caller knows it. Supplies the language's IPA-to-phoneme pairs, which is what lets a respelling be checked against the locale's own table rather than a fixed one. Optional.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.dictionary.<a href="src/onepin/dictionary/client.py">preview_pronunciation</a>(...) -> ApiResponsePronunciationPreviewOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Speak an IPA string so a person can hear a pronunciation before saving it.

`locale` chooses the engine, the voice and the notation: the IPA is converted into the
chosen engine's own phoneme spelling and spoken by a voice for that language. Which
engine ran comes back in `engine`, because the same IPA sounds different on each and two
clips are only comparable within one. `approximations` lists any substitution that was
close rather than exact — show it, since the preview is the evidence somebody saves an
IPA on.

An IPA carrying a phoneme no engine has a token for is a 422 naming the symbols rather
than a rendering with the symbol silently missing. A rendering is stored and reused for
the same engine, voice and phonemes, so replaying is instant, costs nothing and is
counted against neither rate limit (429 past the per-user per-minute or per-workspace
per-day ceiling). Previews cost no credits. Requires the `dictionary:read` scope.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.dictionary.preview_pronunciation(
    ipa="ipa",
    locale="locale",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**ipa:** `str` — The IPA to speak, as a dictionary entry stores it. Converted to the chosen engine's own notation before synthesis; never reinterpreted beyond that.
    
</dd>
</dl>

<dl>
<dd>

**locale:** `str` — The entry's BCP-47 locale (`ko-kr`, `en-us`, ...). **Required**: it selects the engine, the voice and the notation, and there is no safe default — reading a Korean IPA with an American voice and the American vowel rules changes the phonemes, it does not merely accent them. One of `GET /dictionary/languages`.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.dictionary.<a href="src/onepin/dictionary/client.py">scan_script_for_dictionary_entries</a>(...) -> ApiResponseDictionaryScanOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Find which of this workspace's dictionary entries a script mentions.

Use this before running a workflow to show somebody what their dictionary will do to
this script, and to let them narrow it: the `entry_id`s returned here are exactly what
`POST /workflows/{id}/runs` accepts as `{"dictionary": {"mode": "selected",
"entry_ids": [...]}}`, and what `PUT /workflows/{id}/dictionary/exclusions` stores as
the entries one workflow must never apply.

**Workflow-agnostic, so `applied_by_default` is about the LOCALE and not about any one
workflow.** This answers "which of my entries does this script say"; whether a given
workflow applies them also depends on its pronunciation check, its `workspace_dictionary`
policy, and its stored exclusions. Intersect this list with
`GET /workflows/{id}/dictionary/exclusions` to show the per-workflow answer.

**The answer is sized by the script, not by the dictionary.** Only entries whose word
appears in the script are returned, so a workspace with ten thousand entries puts the
same short list in front of a person as one with ten. Matching uses the pipeline's own
word index — lines are the blank-line-delimited paragraphs synthesis speaks, and
`start`/`end` count whitespace-separated words from 0, inclusive — so what this returns
is what the run will act on.

Two kinds of entry are deliberately absent: one with no `ipa` (there is nothing to
apply), and every entry at all when the requested locale is one the pronunciation layer
does not cover (Korean, Japanese, Chinese today) — for those `matches` is empty and
`applied_by_default` is `false`, which is the honest answer rather than a list that
would change no audio.

Reads nothing but this workspace's own entries; creates and charges nothing. Requires
membership and the `dictionary:read` scope.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.dictionary.scan_script_for_dictionary_entries(
    script_text="script_text",
    locale="locale",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**script_text:** `str` — The script to scan, as it would be run.
    
</dd>
</dl>

<dl>
<dd>

**locale:** `str` — BCP-47 locale to scan for (e.g. `ko-kr`). Entries of this locale and of its base language are considered, most specific first — the same fallback the synthesis pipeline uses.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.dictionary.<a href="src/onepin/dictionary/client.py">bulk_create_dictionary_entries</a>(...) -> ApiResponseDictionaryBulkCreateOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Create many dictionary entries at once — the import path for a CSV of pronunciations.

Each row has the same shape as `POST /dictionary` (`word`, `locale`, `ipa`, `type`,
`description`). Parse the CSV client-side and send the rows; this endpoint takes JSON
only, so the file's encoding, quoting and column order stay where the file is.

**A row that cannot be created is skipped, not fatal.** `created` and `skipped` together
account for every submitted row, and a skip carries the row's index, its word and a
`reason`: a `(word, locale)` the workspace already has, one an earlier row in the same
request already claimed, or a locale this deployment does not serve. Re-submitting a
file after fixing part of it therefore does the right thing — what exists is skipped and
the rest lands.

Structural problems are still a 422 for the whole request: a missing `word`, a
malformed locale, an `ipa` over 500 characters, or a field removed in 2026-10
(`language`, `method`, `pronunciation`, `upload_id`) means the column mapping is wrong,
and importing some of a mis-mapped file is worse than importing none of it.

`ipa` is never generated here either — rows without one are created with `ipa: null`
and apply to nothing until somebody fills them in. Returns 200 with the report (not
201: the response describes an import, and a partly-skipped import has no single
created resource). Requires `editor` workspace role and the `dictionary:write` scope.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient, DictionaryCreate
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.dictionary.bulk_create_dictionary_entries(
    entries=[
        DictionaryCreate(
            word="word",
            locale="locale",
        )
    ],
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**entries:** `typing.List[DictionaryCreate]` — Entries to create. Each row has the same shape as `POST /dictionary`.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.dictionary.<a href="src/onepin/dictionary/client.py">update_dictionary_entry</a>(...) -> ApiResponseDictionaryOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Update fields on an existing dictionary entry in the current workspace.

Supports partial updates — only the fields included in the request body are
changed; omitted fields retain their current values. `ipa`, `type` and
`description` can be cleared with an explicit `null`; `null` for `word` or
`locale` is rejected with 422, as these fields are required on the stored
entry. `ipa` is stored exactly as given.

Returns 409 if the new `(word, locale)` combination already exists in the
workspace, and 422 naming the replacement if the body still carries a field
removed in 2026-10 (`language`, `method`, `pronunciation`, `upload_id`).
Requires `editor` workspace role and the `dictionary:write` scope.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.dictionary.update_dictionary_entry(
    entry_id="entry_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**entry_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**word:** `typing.Optional[str]` — Updated surface form. Omit to leave unchanged.
    
</dd>
</dl>

<dl>
<dd>

**locale:** `typing.Optional[str]` — Updated BCP-47 locale. Omit to leave unchanged.
    
</dd>
</dl>

<dl>
<dd>

**ipa:** `typing.Optional[str]` — How the word is pronounced, in IPA. Stored exactly as given: nothing normalises, rewrites or fills it. Get candidates from `POST /dictionary/suggestions` and hear one with `POST /dictionary/preview` before saving it. A blank string is rejected — `null` is how an entry carries no pronunciation. Omit to leave unchanged; send `null` to clear.
    
</dd>
</dl>

<dl>
<dd>

**type:** `typing.Optional[str]` — Free-text category of the entry (e.g. `brand`, `person`, `loanword`). Up to 100 characters; surrounding whitespace is trimmed. Filter on it with `GET /dictionary?type=`. Omit to leave unchanged; send `null` to clear.
    
</dd>
</dl>

<dl>
<dd>

**description:** `typing.Optional[str]` — Updated human-readable note. Omit to leave unchanged; send `null` to clear.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.dictionary.<a href="src/onepin/dictionary/client.py">delete_dictionary_entry</a>(...) -> ApiResponseDict</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Delete a dictionary entry from the current workspace.

The entry is removed from the workspace's dictionary and will no longer
influence synthesis output in subsequent workflow runs. The operation is not
reversible via the API — create a new entry to restore the pronunciation.
Returns an empty `data` object on success. Requires `editor` workspace role
and the `dictionary:write` scope.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.dictionary.delete_dictionary_entry(
    entry_id="entry_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**entry_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## nodes
<details><summary><code>client.nodes.<a href="src/onepin/nodes/client.py">list_nodes</a>() -> ApiListResponseNodePortsOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

List all available node types with their input/output port schemas.

Returns the static structural definition for every node type registered in
the catalog — what ports each node exposes, their names, and expected data
shapes — without runtime-variable values such as available languages or the
TTS model catalog. This endpoint requires no `X-Workspace-Id` header and no
authentication, making it suitable for static documentation generation and
canvas layout tooling.

For the full runtime configuration options a user would pick when wiring up
a specific node (available target languages, provider/model options, voice
picker URL), use `GET /api/v2/nodes/{node_type}` instead.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.nodes.list_nodes()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.nodes.<a href="src/onepin/nodes/client.py">get_node_detail</a>(...) -> ApiResponseNodeDetailOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Return full node definition and runtime configuration options for a node type.

**Deprecated:** use `GET /api/v2/nodes/{node_type}` instead. This v1 variant
inlines the full TTS model catalog under `options.models_by_provider`, which
creates a large response and couples clients to the catalog structure. The v2
endpoint replaces that inline tree with a `providers` HATEOAS href pointing to
the standalone `/api/v1/providers` catalog, so the model list is fetched lazily
only when needed.

Unlike `GET /nodes` (which returns only static port schemas), this endpoint
returns the runtime values a caller uses to configure a node: supported target
languages derived from deployment settings, the available model catalog, and a
HATEOAS link to the workspace-scoped voice list. Requires `X-Workspace-Id`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.nodes.get_node_detail(
    node_type="node_type",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**node_type:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.nodes.<a href="src/onepin/nodes/client.py">get_node_detail_v2</a>(...) -> ApiResponseNodeDetailOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Return full node definition and runtime configuration options for a node type (v2).

Extends `GET /api/v1/nodes/{node_type}` by replacing the large inline model
catalog (`options.models_by_provider`) with a `providers` HATEOAS href pointing
to `GET /api/v1/providers`. Clients follow that link to load the model list and
each model's configuration schema only when the user opens the relevant
configuration panel, rather than receiving it in every node-detail response.

The `voices` HATEOAS href (with its provider, model, and language filter
parameters) is unchanged from v1, so the voice picker does not require a
catalog call. Supported target languages are resolved from deployment settings
at request time. Requires `X-Workspace-Id` and the `catalog:read` scope.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.nodes.get_node_detail_v2(
    node_type="node_type",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**node_type:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## providers
<details><summary><code>client.providers.<a href="src/onepin/providers/client.py">list_catalog_providers</a>(...) -> ApiListResponseCatalogProviderOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

List all available speech synthesis providers in the catalog.

Returns the speech synthesis providers available to your account — each with its
display name, number of available models, a `beta` badge flag, and a HATEOAS
`models` link to `GET /providers/{provider}/models`. The response contains only
customer-facing metadata; cost, credentials, and base URLs are never included.

Staff can restrict a provider or an individual model to internal accounts or to
paying customers. Restricted entries are omitted from this list entirely rather
than returned and marked, so the list is exactly what your account may use. `beta`
is a display badge only and never affects availability; a provider carries it only
when EVERY model available to you under it is beta, so a single experimental model
among mature ones is badged on the model rather than on the provider.

This endpoint is the starting point for building a provider/model/voice
selection flow. The typical traversal is: list providers → follow `models`
link → follow `voices` link for the chosen model. Requires `X-Workspace-Id`
and the `catalog:read` scope.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.providers.list_catalog_providers()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.providers.<a href="src/onepin/providers/client.py">get_catalog_provider</a>(...) -> ApiResponseCatalogProviderOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Get a single speech synthesis provider by its canonical identifier.

Returns the same shape as an item in `GET /providers` — display name, model
count, `beta`, and a HATEOAS `models` link — but scoped to a single provider.
Returns 404 if the provider identifier is not recognized or is not available to
your account. The canonical identifier is the lowercase slug returned in the
`provider` field of the list response.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.providers.get_catalog_provider(
    provider="provider",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**provider:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.providers.<a href="src/onepin/providers/client.py">list_catalog_provider_models</a>(...) -> ApiListResponseCatalogModelOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

List the models available to your account for a given provider.

Returns each model's display name, content type, live `voice_count` (the
number of platform voices catalogued under that model that can produce an
officially supported locale on it — the same population the model's `voices`
link returns), a `beta` badge flag, and
a `controls` map describing the canonical provider-agnostic parameters supported
by the model (e.g. speed, stability). Also includes `config_schema` for
back-compat — new integrations should prefer `controls` as the authoritative
parameter description. Each item includes a HATEOAS `voices` link to the paginated
voice list for that model.

Models staff have restricted to internal accounts or paying customers are omitted
unless your account qualifies. Returns 404 if the provider is not recognized or
has no models available to your account.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.providers.list_catalog_provider_models(
    provider="provider",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**provider:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.providers.<a href="src/onepin/providers/client.py">list_catalog_provider_model_voices</a>(...) -> ApiCountedListResponseCatalogVoiceOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

List platform voices available for a specific provider and model.

Returns a paginated list of voices from the platform catalog (system
workspace) that declare support for the given `model`. A voice can appear
under multiple models when its `supported_models` list includes more than
one entry; voices with no supported models are excluded from all model
listings.

Voices are restricted to the officially supported locales, judged against THIS
model: a voice whose official locale lives only on a sibling model is not listed
here, and `supported_languages` carries only official locales. A voice for which
the provider supplied no authoritative locale data for this model is excluded too.
The `voice_count` on the model card that links here counts the same population.

Each voice includes gender, age, accent, supported locales, and a short-lived
presigned `preview_url` for the audio sample — do not cache these URLs across
sessions. The response `pagination.total` field reflects the total match count
for the provider/model pair.

For the workspace voice picker (which merges platform and workspace-scoped
voices and supports favorite/similarity filtering), use `GET /voices` with
`?provider=` and `?model=` query parameters instead.

Returns 404 if the provider or model is not recognized or is not available to
your account.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.providers.list_catalog_provider_model_voices(
    provider="provider",
    model="model",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**provider:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**model:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**offset:** `typing.Optional[int]` — Zero-based pagination offset.
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Page size (max 100).
    
</dd>
</dl>

<dl>
<dd>

**provider_voice_id:** `typing.Optional[str]` — Return only the voice with this provider voice id (at most one row). Use it to read one voice's `emotion_options` without paging through a model's whole voice list.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.providers.<a href="src/onepin/providers/client.py">get_catalog_provider_model</a>(...) -> ApiResponseCatalogModelOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Get a single model for a given provider.

Returns the same shape as an item in `GET /providers/{provider}/models`,
including `controls` (canonical parameter map), `config_schema` (for
back-compat), live `voice_count`, `beta`, and a HATEOAS `voices` link. Returns
404 if the provider or model identifier is not recognized or is not available to
your account.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.providers.get_catalog_provider_model(
    provider="provider",
    model="model",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**provider:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**model:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## templates
<details><summary><code>client.templates.<a href="src/onepin/templates/client.py">list</a>(...) -> ApiListResponseTemplateOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Browse the public template gallery across all workspaces.

Returns only templates that have an active published snapshot (`is_public=true`,
`published_definition` set, not unpublished). Results come from any workspace —
the gallery is intentionally cross-workspace so callers can discover shared
starting points regardless of their own workspace membership.

Does not require `X-Workspace-Id`, so callers without a workspace (e.g. during
onboarding) can still browse. The response reflects the published snapshot for
each row, not any unpublished draft edits.

Dual-auth: Bearer JWT or API key (scope `templates:read`).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.templates.list()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**category:** `typing.Optional[typing.List[TemplateCategory]]` — Filter by category. Repeat the parameter for OR logic, e.g. `?category=media&category=creative`.
    
</dd>
</dl>

<dl>
<dd>

**search:** `typing.Optional[str]` — Full-text search over template name and description.
    
</dd>
</dl>

<dl>
<dd>

**sort:** `typing.Optional[ListTemplatesRequestSort]` — Sort order: `recent` (last published), `popular` (most cloned), or `name` (alphabetical).
    
</dd>
</dl>

<dl>
<dd>

**offset:** `typing.Optional[int]` — Zero-based offset for page navigation.
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Maximum number of templates to return (1–100).
    
</dd>
</dl>

<dl>
<dd>

**favorites_only:** `typing.Optional[bool]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.templates.<a href="src/onepin/templates/client.py">create_template</a>(...) -> ApiResponseTemplateOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Create a reusable workflow template in the current workspace.

Templates are workspace-private on creation (`is_public=false`, `is_starter=false`).
The full `WorkflowDefinition` (graph + execution config) is validated at write
time — structural errors (duplicate node/edge IDs, port mismatches, etc.) surface
here rather than when a caller later clones the template into a workflow.

Use this to capture a workflow configuration you intend to reuse or share. To
make a template available in the public gallery, an admin must mark it public
via the admin API. To create a runnable workflow from an existing template,
use `POST /templates/{id}/clone` instead.

Requires workspace `editor` role or higher. A signed-in person: a Clerk session, or the
MCP connector's OAuth token (`save_workflow_as_template`); not an API key.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.templates.create_template(
    name="name",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**name:** `str` — Display name for the template (1–200 characters, not blank).
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**description:** `typing.Optional[str]` — Optional human-readable description shown in the gallery (max 2,000 characters).
    
</dd>
</dl>

<dl>
<dd>

**category:** `typing.Optional[TemplateCategory]` — Optional category tag used for gallery filtering.
    
</dd>
</dl>

<dl>
<dd>

**definition:** `typing.Optional[WorkflowDefinitionInput]` — Full workflow definition (graph + execution config). Validated at write time — structural errors are rejected with 422.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.templates.<a href="src/onepin/templates/client.py">get</a>(...) -> ApiResponseTemplateOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Fetch a single template by ID.

Returns the template if it is visible to the caller: templates owned by the
caller's workspace are returned with the live draft definition; public/starter
templates from other workspaces are returned with the published snapshot.

Returns 404 for templates that exist but are not visible to the caller (not
owned, not public, not a starter) — same response as for a missing ID.

Dual-auth: Bearer JWT or API key (scope `templates:read`).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.templates.get(
    template_id="template_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**template_id:** `str` — Case-sensitive 8-character base62 template identifier.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.templates.<a href="src/onepin/templates/client.py">delete_template</a>(...) -> ApiResponseDict</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Delete a template owned by the caller's workspace.

The delete is a soft delete — the record is hidden from the gallery and
all visibility checks immediately, but is not physically removed. Any
workflows previously cloned from this template are unaffected; clone
creates an independent copy of the definition at clone time.

Restrictions:
- Only the owning workspace may delete its templates (403 otherwise).
- Platform starter templates (`is_starter=true`) cannot be deleted (403).

Requires workspace `editor` role or higher.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.templates.delete_template(
    template_id="template_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**template_id:** `str` — Case-sensitive 8-character base62 template identifier.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.templates.<a href="src/onepin/templates/client.py">update_template</a>(...) -> ApiResponseTemplateOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Update a template owned by the caller's workspace.

All fields are optional (omit to keep the stored value). When `definition`
is supplied it is a full replace — send the complete graph, not a partial
diff. Structural validation runs on write, same as `POST /templates`.

Restrictions:
- Only the owning workspace may update its templates (403 otherwise).
- Platform starter templates (`is_starter=true`) are read-only via this
  endpoint regardless of workspace ownership (403).
- Updates apply only to the draft/live definition; the published gallery
  snapshot is not updated until an admin republishes.

Requires workspace `editor` role or higher.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.templates.update_template(
    template_id="template_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**template_id:** `str` — Case-sensitive 8-character base62 template identifier.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**name:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**description:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**category:** `typing.Optional[TemplateCategory]` 
    
</dd>
</dl>

<dl>
<dd>

**definition:** `typing.Optional[WorkflowDefinitionInput]` — Full-replace on PATCH. Omit to keep the stored value. Explicit `null` is rejected — there is no 'empty graph' use-case worth the ambiguity. The union with `null` here only makes omission easy for FE clients; see `reject_null_definition` for the runtime guard.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.templates.<a href="src/onepin/templates/client.py">estimate_template</a>(...) -> ApiResponseTemplateEstimateResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Estimate the credit cost of running a workflow built from this template.

Returns a per-unit pricing guide expressed in credits per
`unit_chars` input characters (default 1,000). Because the template does not
contain the caller's actual script, the estimate uses a synthetic fixed-length
input to compute a reproducible per-unit rate. Multiply by your expected
character count to project total cost.

The response distinguishes variable costs (scale with script length, e.g.
synthesis) from fixed costs (apply once per run regardless of length). A
node-level breakdown is included so callers can see which processing steps
drive the cost.

Results are cached against the template definition and current pricing rates.
`cache_status` indicates whether this response was served from cache (`hit`),
computed fresh (`miss`), or recomputed because the definition or rates changed
(`stale`).

Visibility rules match `GET /templates/{id}` — own-workspace templates use the
draft definition; cross-workspace templates use the published snapshot.

Dual-auth: Bearer JWT or API key (scope `templates:read`).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.templates.estimate_template(
    template_id="template_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**template_id:** `str` — Case-sensitive 8-character base62 template identifier.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.templates.<a href="src/onepin/templates/client.py">clone</a>(...) -> ApiResponseWorkflowOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Create a runnable workflow in the caller's workspace from a template.

This is the primary way to use a template: it produces a new `Workflow`
owned by the caller's workspace, ready to accept scripts and run jobs.

Use `body.name` to set the workflow name; omit it (or send blank/whitespace)
to name the workflow after the template itself — an inherited template name
that uses characters workflow names disallow is stripped down to them, or
replaced by a placeholder name if nothing usable remains. Workflow names are
not unique within a workspace, so cloning the same template twice succeeds
and yields two workflows with the same name.

Cross-workspace clones (gallery/starter templates) copy the published
snapshot so unpublished draft edits made by the template owner never leak to
other workspaces. Same-workspace clones copy the live draft definition.

Use `GET /templates/{id}/estimate` first to preview credit costs before
committing to a clone and run. Use `POST /workflows/{id}/duplicate` to copy
an existing workflow rather than starting from a template.

Requires workspace `editor` role or higher.
Dual-auth: Bearer JWT or API key (scope `workflows:write`).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.templates.clone(
    template_id="template_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**template_id:** `str` — Case-sensitive 8-character base62 template identifier.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**name:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.templates.<a href="src/onepin/templates/client.py">favorite_template</a>(...) -> ApiResponseTemplateOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Add a template to the current user's favorites.

Favorites are per-user, not per-workspace — the same favorite list is
visible regardless of which workspace the caller is currently acting in.
Any template visible to the caller (own workspace, public, or starter) can
be favorited.

Returns 404 when the template does not exist or is not visible to the caller.
Calling this endpoint on an already-favorited template is idempotent (returns
200 with the template). Use `DELETE /templates/{id}/favorite` to remove.
Does not require `X-Workspace-Id`. A signed-in person: a Clerk session, or the MCP
connector's OAuth token (`favorite_template`); not an API key.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.templates.favorite_template(
    template_id="template_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**template_id:** `str` — Case-sensitive 8-character base62 template identifier.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.templates.<a href="src/onepin/templates/client.py">unfavorite_template</a>(...) -> ApiResponseDict</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Remove a template from the current user's favorites.

Idempotent and non-enumerating: returns an empty success response whether
or not the favorite or the template exists. Does not require `X-Workspace-Id`.
A signed-in person, as for adding one.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.templates.unfavorite_template(
    template_id="template_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**template_id:** `str` — Case-sensitive 8-character base62 template identifier.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## voices
<details><summary><code>client.voices.<a href="src/onepin/voices/client.py">list</a>(...) -> ApiCountedListResponseVoiceOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

List TTS voices available to the current workspace.

Every filter accepts repeat-key OR semantics:
`?gender=female&gender=neutral&category=narration&source=platform&source=workspace`.
Filters combine across fields with AND; within a field, values OR. `control` is the
exception: its values AND, and one model of the voice must support all of them.

Hybrid search: when `search` is a non-empty string, semantic search is enabled
for the deployment (`VOICE_SEMANTIC_SEARCH_ENABLED`), and the text embedder is
available, `search` runs a hybrid of SEMANTIC relevance — meaning, not keywords, so
"cheerful" also surfaces "bright/upbeat" voices, over the platform voices that carry a
profile embedding — AND a keyword arm that matches the voice NAME (plus descriptor/tags),
which also surfaces voices with no embedding and workspace-owned voices in scope, so a
voice literally named by the query is found. Both arms honor the same filters and are
fused into one ranking. In that mode `sort`/`order` are IGNORED (relevance order wins).
If semantic search is disabled, the embedder is
unavailable, or the embed call fails, `search` transparently falls back to the
lexical name/tag/descriptor match described below — the response shape
(`ApiCountedListResponse[VoiceOut]`) is identical either way.

`provider_voice_id` is the exact vendor wire id and is a FILTER, not a search: it is
never matched by `search` (see the repository predicate for why an ILIKE arm on that
column would rewrite the ranking of every name query), and sending it takes the lexical
path — there is nothing for a semantic ranking to order. It ANDs with every other
filter, including `search`, and the same wire id may be held by more than one visible
row (your own imported voice and the platform catalog row are both admitted, by
design), so it can return several voices; add `provider` to narrow to one vendor.

`language` matches a voice when any of its declared locales matches any
requested value. A voice with no declared locales matches NO `language`
filter — it must positively declare a locale to surface under it. This holds
for platform and user-uploaded voices alike: an unclassified platform voice
(catalog gap) is not treated as general-use, and a user-uploaded/cloned voice
with no locale stays "language unknown" pending clone-flow detection.

Passing `language` also fills `language_sample_url` on every row that has a clip
in it — the same audio `GET /voices/{voice_id}/preview?language=` serves, so a
caller auditioning a shortlist can play the locale-correct take straight from the
list instead of a request per voice. `language_sample_locale` reports the region
actually served. Both are null without the filter; `sample_url` is unaffected and
still does not follow it.

Platform voices are restricted to the officially supported locales: a platform
voice that declares no official locale is not returned, and the locale arrays on
the voices that are returned (`supported_languages`,
`model_capabilities[].supported_languages`, `preview_locales`) list only official
locales. A bare family code counts as official when the family is supported
(`ko` qualifies because `ko-kr` is), matching the `language` filter above. Voices
your workspace owns — imported, recorded, or uploaded — are exempt from both the
exclusion and the narrowing: they routinely carry no declared locale at all, and
hiding them would remove a customer's own voices from their own list.

`buildable=true` narrows platform voices to the ones that can actually be
SYNTHESIZED for `language`: the voice must have a measured `(provider, model, locale)`
pair that clears the quality floors used by automatic voice selection, on a provider
and model that are enabled, currently routable for synthesis, and carry a billable
rate (or one your workspace holds a valid BYOK key for), and the voice must itself be
able to speak that locale on that model.
Without it the list is a raw catalogue browse that can return a voice a run would
refuse — the same voice the assistant's own cards never offer. It **requires**
`language` (422 otherwise): the measurements are per-locale, so "buildable" has no
meaning until you say buildable for what. Repeating `language` asks whether the voice
is buildable for AT LEAST ONE of them, and each locale is judged whole: a voice
measured only for `en-us` is not returned for `?language=en-gb&language=en-us` unless
it can speak `en-us` itself. Voices your workspace owns are returned
either way — nothing measures a customer's own voice, so there is no pair to clear.
`pagination.total` follows the same narrowing, so paging cannot walk past the gate.
Transient provider health is deliberately NOT part of this filter; a vendor whose
circuit breaker is open still lists. A vendor whose credentials cannot be resolved at
all is a different case and IS excluded — that failure is not transient.

`GET /voices/facets` does NOT take this parameter, so its chip counts are ungated and
a chip can over-count relative to a `buildable=true` page. Gating them needs the
LANGUAGE dimension evaluated per candidate locale — a language chip self-excludes the
`language` filter this gate is defined against, so reusing the request's own locales
would count every chip against the locale already selected — and that is a separate
change from this one.

Multi-sort: `sort` and `order` are parallel lists. `?sort=uses_count&sort=name&order=desc&order=asc`
orders primarily by uses_count DESC, secondarily by name ASC. When `order`
is shorter than `sort`, missing entries default per-field:
`name=asc, created_at=desc, uses_count=desc`. When `sort` is omitted, list
defaults to newest-first (or most-recently-favorited-first if
`favorites_only=true`). Every sort path appends `Voice.id ASC` as a
deterministic tiebreaker for pagination stability.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.voices.list()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**offset:** `typing.Optional[int]` — Number of results to skip for pagination.
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Maximum number of results to return (1–100).
    
</dd>
</dl>

<dl>
<dd>

**favorites_only:** `typing.Optional[bool]` — When true, return only voices in the workspace's favorites list.
    
</dd>
</dl>

<dl>
<dd>

**source:** `typing.Optional[typing.List[ListVoicesRequestSourceItem]]` — Repeat for OR across scopes: `platform` for system-provided voices, `workspace` for workspace-owned voices.
    
</dd>
</dl>

<dl>
<dd>

**gender:** `typing.Optional[typing.List[VoiceGender]]` — Repeat for OR
    
</dd>
</dl>

<dl>
<dd>

**age:** `typing.Optional[typing.List[VoiceAge]]` — Repeat for OR
    
</dd>
</dl>

<dl>
<dd>

**energy:** `typing.Optional[typing.List[VoiceEnergy]]` — Repeat for OR. The value comes from the AI voice profile. A voice with no profile matches no value.
    
</dd>
</dl>

<dl>
<dd>

**control:** `typing.Optional[typing.List[VoiceControl]]` — Repeat for AND: a voice matches when one of its models supports every listed control. `emotion` matches only a voice that has an emotion other than neutral. With `model`, the model that supports the controls must be one of the selected models.
    
</dd>
</dl>

<dl>
<dd>

**category:** `typing.Optional[typing.List[VoiceCategory]]` — Repeat for OR
    
</dd>
</dl>

<dl>
<dd>

**accent:** `typing.Optional[typing.List[VoiceAccent]]` — Repeat for OR
    
</dd>
</dl>

<dl>
<dd>

**search:** `typing.Optional[str]` — Searches name, tags, and the voice's summary-derived descriptor text (closely tracks the served description; summary beyond 200 chars is not searched).
    
</dd>
</dl>

<dl>
<dd>

**provider_voice_id:** `typing.Optional[str]` — Exact vendor wire id (the value submitted to the provider for synthesis). Case- and whitespace-sensitive apart from surrounding blanks; not a substring match and not part of `search`. Pair with `provider` to disambiguate: a wire id may be held by more than one row (your own imported voice and the platform catalog row), so this filter can legitimately return several voices. Ranking is skipped — an exact id has nothing to rank — so `sort`/`order` apply as on a plain browse.
    
</dd>
</dl>

<dl>
<dd>

**sort:** `typing.Optional[typing.List[ListVoicesRequestSortItem]]` — Repeat for multi-sort. Pairs with `order` index-wise.
    
</dd>
</dl>

<dl>
<dd>

**order:** `typing.Optional[typing.List[ListVoicesRequestOrderItem]]` — Parallel to sort[]; shorter is padded with per-field defaults.
    
</dd>
</dl>

<dl>
<dd>

**buildable:** `typing.Optional[bool]` — Return only voices that can actually be synthesized for `language`: the measured quality floors, a provider/model that is enabled AND currently routable, and a billable rate (or your own BYOK key). Requires `language`; each repeated value is judged on its own. Voices your workspace owns are always returned.
    
</dd>
</dl>

<dl>
<dd>

**min_naturalness:** `typing.Optional[int]` — Keep only voices rated at least this naturalness band (1-5) in ANY of the requested `language` values — or in any of their languages when no `language` is given — rated on the requested `model`(s) when set. Unrated voices (including every voice your workspace owns) are excluded. Rows then carry `naturalness_match`, the locale each voice qualified on.
    
</dd>
</dl>

<dl>
<dd>

**pace:** `typing.Optional[typing.List[VoicePaceBand]]` — Repeat for OR: keep only voices whose speaking pace falls in one of the named bands (`slow` < 0.9, `normal` 0.9 to 1.1, `fast` > 1.1, where 1.0 is the median voice of the locale). A pace is relative to one locale, so a voice passes when any of its models measured in a requested `language` falls in a band, or in ANY language when no `language` is given (a voice fast in one language and normal in another then matches both), narrowed to the requested `model`s when that is set too. Voices with no measured pace, every workspace-owned voice among them, are excluded.
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[typing.List[str]]` — Repeat for OR, e.g. ?provider=elevenlabs&provider=rime
    
</dd>
</dl>

<dl>
<dd>

**model:** `typing.Optional[typing.List[str]]` — Repeat for OR. Filters platform voices by TTS model, e.g. ?model=arcana&model=sonic-2
    
</dd>
</dl>

<dl>
<dd>

**language:** `typing.Optional[typing.List[ListVoicesRequestLanguageItem]]` — Repeat for OR, e.g. ?language=en-us&language=ko-kr
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.voices.<a href="src/onepin/voices/client.py">get_voice_facets</a>(...) -> ApiResponseVoiceFacetsOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Filter-bar options (chips) for the voice browser, one list per dimension.

Returns `providers`, `models`, `languages` (data-driven) plus `genders`,
`ages`, `energies`, `categories`, `accents`, `controls` (fixed enums) as `VoiceFacetItem[]` so the FE
builds the whole filter bar — with per-chip count badges — in a single request
instead of hardcoding option lists (mirrors `GET /dictionary/languages`). Each
item is `{value, label, count}`: `value` is passed straight back to
`GET /voices`; `label` is the display name for providers/models and `null`
elsewhere (the FE owns language + enum labels); `count` is the number of
matching voices. A language surfaces as one chip keyed by its canonical
allowlist locale: every declared locale is folded onto the locale the
`GET /voices` filter would match it against (bare `ko` and regioned `ko-kr`
both count under `ko-kr`), so variants never split into duplicate chips for
the identical filter. Model counts include only voices that explicitly declare
the model. Language counts include voices that declare the exact regional locale
plus voices that declare its bare family (`en` contributes to every supported
`en-*` locale). A voice with no declared `supported_models` is "general use" —
`GET /voices` matches it against every model filter but no `models` chip counts
it, so a model chip's count can be lower than the `GET /voices?model=` result.
Languages have no such gap: no-locale voices are excluded from both the language
chips and `GET /voices?language=`, so language chip counts match the row counts.

Accepts the SAME filters as `GET /voices` (tab scope `source`/`favorites_only`,
plus `provider`/`model`/`language`/`gender`/`age`/`energy`/`control`/`category`/`accent`/`search`).
`count` is context-aware (faceted search): each dimension's counts apply every
OTHER active filter but exclude that dimension's own selection — e.g. with
`provider=elevenlabs` the language counts are scoped to ElevenLabs, while the
provider chips still show every provider so the caller can switch. `controls` is
the exception: `control` is AND, so its counts keep the selected controls, and a
value's count is the number of voices that match every current filter plus that value.

`search` follows the SAME two modes as `GET /voices` (see `_semantic_search_active`).
In SEMANTIC mode (flag on, embedder available, platform in scope) the chips are
counted over the population the semantic list can return — every active filter, plus
"carries a description embedding OR is in the current ranked set" (the ANN only ranks
embedded voices; the keyword arm contributes the rest) — so the chips describe the
voices the list actually shows and never collapse to "No matches" on a query that has
no literal name/tag hit. Per-dimension self-exclusion applies in full, exactly as in
lexical mode. Counts are clamped to `VOICE_SEARCH_MAX_RANKED`, because the semantic
list's `pagination.total` is that same capped ranked-set size — so a chip's `count` is
the number of rows `GET /voices` returns once that value is selected. Two bounded
exceptions: a voice reachable only through the keyword arm is counted only under the
value already selected (the ranked set is computed under the current filters), and
ANN recall can return fewer rows than the chip promises. In the LEXICAL
fallback (flag off / no embedder / non-platform source / embed fault) `search` is the
`name`/`descriptor`/`tags` ILIKE and counts are exact (no cap), exactly as before.

No `buildable` parameter: unlike `GET /voices` these counts are NOT narrowed to
synthesizable voices, so against a `buildable=true` page a chip can over-count. The
language dimension is why — a language chip deliberately self-excludes the `language`
filter that gate is defined against, so it has to be evaluated per candidate locale
rather than against the request's own, and the legacy-JSONB half of the language count
is aggregated in Python with no query to attach it to.

Chips are drawn from the same population `GET /voices` returns, so the
official-locale restriction applies here too and no chip can open an empty page.
For the `model` dimension the restriction is evaluated per capability row rather
than per voice — a voice whose only official locale sits on a sibling model does
not count toward this model's chip, because `GET /voices?model=` would not return
it either.

Count-0 policy: data-driven dimensions omit count-0 values (only present ones,
each a valid `GET /voices` filter — providers/models restricted to the enabled
catalog, languages to the supported-locale allowlist, so a chip never 422s).
Enum dimensions always return the full enum in natural order, count-0 included,
for the FE to grey out.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.voices.get_voice_facets()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**favorites_only:** `typing.Optional[bool]` — Favorites tab scope
    
</dd>
</dl>

<dl>
<dd>

**source:** `typing.Optional[typing.List[GetVoiceFacetsApiV1VoicesFacetsGetRequestSourceItem]]` — Tab scope — repeat for OR, same values as GET /voices (e.g. platform, workspace)
    
</dd>
</dl>

<dl>
<dd>

**gender:** `typing.Optional[typing.List[VoiceGender]]` — Repeat for OR
    
</dd>
</dl>

<dl>
<dd>

**age:** `typing.Optional[typing.List[VoiceAge]]` — Repeat for OR
    
</dd>
</dl>

<dl>
<dd>

**energy:** `typing.Optional[typing.List[VoiceEnergy]]` — Repeat for OR. The value comes from the AI voice profile. A voice with no profile matches no value.
    
</dd>
</dl>

<dl>
<dd>

**control:** `typing.Optional[typing.List[VoiceControl]]` — Repeat for AND: a voice matches when one of its models supports every listed control. `emotion` matches only a voice that has an emotion other than neutral. With `model`, the model that supports the controls must be one of the selected models.
    
</dd>
</dl>

<dl>
<dd>

**category:** `typing.Optional[typing.List[VoiceCategory]]` — Repeat for OR
    
</dd>
</dl>

<dl>
<dd>

**accent:** `typing.Optional[typing.List[VoiceAccent]]` — Repeat for OR
    
</dd>
</dl>

<dl>
<dd>

**search:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**min_naturalness:** `typing.Optional[int]` — Keep only voices rated at least this naturalness band (1-5) in ANY of the requested `language` values — or in any of their languages when no `language` is given — rated on the requested `model`(s) when set. Unrated voices (including every voice your workspace owns) are excluded. Rows then carry `naturalness_match`, the locale each voice qualified on.
    
</dd>
</dl>

<dl>
<dd>

**pace:** `typing.Optional[typing.List[VoicePaceBand]]` — Repeat for OR: keep only voices whose speaking pace falls in one of the named bands (`slow` < 0.9, `normal` 0.9 to 1.1, `fast` > 1.1, where 1.0 is the median voice of the locale). A pace is relative to one locale, so a voice passes when any of its models measured in a requested `language` falls in a band, or in ANY language when no `language` is given (a voice fast in one language and normal in another then matches both), narrowed to the requested `model`s when that is set too. Voices with no measured pace, every workspace-owned voice among them, are excluded.
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[typing.List[str]]` — Repeat for OR, e.g. ?provider=elevenlabs&provider=rime
    
</dd>
</dl>

<dl>
<dd>

**model:** `typing.Optional[typing.List[str]]` — Repeat for OR. Filters platform voices by TTS model, e.g. ?model=arcana&model=sonic-2
    
</dd>
</dl>

<dl>
<dd>

**language:** `typing.Optional[typing.List[str]]` — Repeat for OR, e.g. ?language=en-us&language=ko-kr
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.voices.<a href="src/onepin/voices/client.py">recommend_voices</a>(...) -> ApiListResponseVoiceRecommendedOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Recommend voices for a language — the ranked answer, not a catalogue page.

`GET /voices` is a browse: it answers "what exists" and orders by whatever `sort`
says, defaulting to newest-first. That is the right shape for a person scrolling a
catalogue and the wrong one for a caller that will put three voices in front of
someone — there, WHICH three is the entire recommendation, and "most recently added"
is not an opinion about quality.

This endpoint is the selection half of automatic voice choice, the same one the
in-product assistant's cards are built from, and it is deliberately a separate route
rather than a mode of the list: browse and recommend disagree about vendors on
purpose. A company may be excluded from what we OFFER automatically while staying
fully browsable and fully usable when a customer asks for it by name, so the policy
belongs to the surface that offers rather than the one that lists.

What it applies, and the list does not:

* **Measured quality floors, as a GATE.** Every voice offered clears the naturalness
  and noise floors. Tier-lexicographic ranking then decides, per voice, which of its
  models it is offered under — quality tier first, price only within a tier, which
  axis leads following the workspace's Auto-route setting.
* **Spread across companies — and the returned ORDER is that spread, not a quality
  ranking.** Companies are taken in turn in a seed-derived order, and within a
  company the voices are seed-shuffled too, so one large catalogue cannot sweep the
  slate. Do not present the first row as the best one: three voices that all clear
  the floors sit inside one tier width, which is below what the measurement can
  resolve, so ordering them by score would claim a precision that is not there. The
  order is stable for the same request, which is what makes `exclude`/`offer_round`
  the way to get different ones rather than re-asking and hoping.
* **Build re-resolution.** Every voice is re-resolved through the same gate a run
  uses, and `recommended_model` is that gate's answer — so a recommendation cannot
  name a pairing synthesis would then refuse.

`exclude` plus `offer_round` is how "show me different ones" works: pass the ids
already shown and raise the round. The slate is deterministic in its inputs, so the
same request returns the same voices — paging is the caller's to drive, not a
hidden cursor's.

`provider`, `model`, `gender` and `age` narrow the eligible pool without turning this
into a browse.

`style` is how the customer said it should SOUND, in their words. It ranks by meaning
inside the same eligibility, and it is not the same request as `GET /voices?search=`,
which fuses a NAME-matching arm into the ranking and applies neither the vendor
steer-away nor the hard gender filter a stated style implies. Ask for a name there and
for a sound here. A future `similar_to` will add the third route — voices near one the
customer already chose — and is intentionally not part of this cut.

An empty `data` means nothing is buildable for this language under these constraints,
which is a real answer and not an error.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.voices.recommend_voices(
    language="language",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**language:** `str` — Locale the voices must speak, e.g. `ko-kr`. A bare family widens to the product default.
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — How many to recommend (1–6).
    
</dd>
</dl>

<dl>
<dd>

**exclude:** `typing.Optional[typing.List[str]]` — Voice ids already offered. Repeat for each; newest kept when over the cap.
    
</dd>
</dl>

<dl>
<dd>

**offer_round:** `typing.Optional[int]` — Increment to draw a different slate of equally-ranked voices.
    
</dd>
</dl>

<dl>
<dd>

**gender:** `typing.Optional[typing.List[VoiceGender]]` — Repeat for OR
    
</dd>
</dl>

<dl>
<dd>

**age:** `typing.Optional[typing.List[VoiceAge]]` — Repeat for OR
    
</dd>
</dl>

<dl>
<dd>

**style:** `typing.Optional[str]` — How it should SOUND, in the customer's words — 'a calm professional woman'. Not a name.
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[typing.List[str]]` — Repeat for OR, e.g. ?provider=elevenlabs&provider=rime
    
</dd>
</dl>

<dl>
<dd>

**model:** `typing.Optional[typing.List[str]]` — Repeat for OR. Filters platform voices by TTS model, e.g. ?model=arcana&model=sonic-2
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.voices.<a href="src/onepin/voices/client.py">find_voices_similar_to_audio</a>(...) -> ApiListResponseVoiceSimilarOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Find the catalog voices that sound most like a clip you upload.

`GET /voices/{id}/similar` answers "more voices like this one", and can only start
from a voice already in the catalog. This one starts from a recording: send a few
seconds of someone speaking and it returns the closest catalog voices, ranked, with
previews — for the customer who liked a voice they heard somewhere else.

Send the clip as the **raw request body**, not multipart and not base64. `Content-Type`
is a hint only: the format is decided by the file's own magic bytes, so a browser
recording's `audio/webm;codecs=opus` and a mislabelled `.wav` both work, and something
that is not audio at all is a 415 rather than a confidently wrong answer. MP3, M4A/AAC,
OGG and FLAC are taken as-is. WAV, and a browser recording's WebM or MP4, are
re-encoded on the way through.

A few seconds of clear speech is ideal, and a speaker fingerprint stops improving well
before the limit. A clip longer than 30 seconds is not refused: its first 30 seconds are
matched. A clip under a second, one that is mostly silence, or one with no speech in it
is refused with a message saying which, because each is fixable by the person who sent
it.

**The clip is not stored.** It exists in this API process for the length of this
request and is then dropped: there is no upload row, no object in storage, and so
nothing to retain or delete. What is briefly kept is the 256-number voice fingerprint
derived from it, cached for a few minutes against the clip's content hash, so narrowing
by `language` or asking for a different `limit` does not re-analyze the same file.

The results, their scoping and their `similarity_score` are exactly
`GET /voices/{id}/similar`'s: platform voices plus your own workspace's, restricted to
officially supported locales, with voices from providers your account cannot use left
out. `similarity_score` is the raw cosine similarity. **Do not render it as a
percentage match.** The catalog's fingerprints come from clean studio previews, so a
phone recording or a clip with music under it scores structurally lower than a
catalog-to-catalog comparison would — the ORDER is meaningful, the absolute number is
not comparable to the sibling endpoint's.

Returns 503 when voice matching is not configured in this environment or the
fingerprint service is failing; retry after the indicated `Retry-After`. Rate limited
per user, more tightly than the general API, because each call runs a fingerprint
analysis. Sets `Cache-Control: no-store` — the response bakes in short-lived presigned
preview URLs.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
client.voices.find_voices_similar_to_audio(...)
```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**request:** `typing.Union[bytes, typing.Iterator[bytes], typing.AsyncIterator[bytes]]` — The reference clip's raw bytes. Not multipart, not base64.
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Number of similar voices to return (1–50).
    
</dd>
</dl>

<dl>
<dd>

**language:** `typing.Optional[typing.List[str]]` — Repeat for OR, e.g. ?language=en-us&language=ko-kr
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.voices.<a href="src/onepin/voices/client.py">measure_audio_pace</a>(...) -> ApiResponseVoiceAudioPaceOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

How fast a clip is spoken, for a graph beside `POST /voices/similar-by-audio`'s results.

Send the same clip you sent to `/similar-by-audio`, the same way (raw request body) and
under the same rules: the formats it takes, 5 MB at most, only the first 30 s measured
when it is longer, and the same refusals for a clip that is too short, too quiet or not
audio.

`pace` is in the same unit as each voice's `pace` (1.0 = the median catalog voice of
`reference_locale`), so the clip and the returned voices can be drawn on one scale.
`timeline` is the pace about every 6 s. An overall `pace` needs 5 s of speech; a shorter
clip gets its timeline only, with `unmeasured_reason` saying why. Under 10 s of speech the
pace is `approximate` (off by about 8% typically, up to about 20%). The pace is counted in
the detected `language`, which is worth showing: a wrongly detected language gives a
wrong pace.

The clip is transcribed to time its words and then dropped: nothing is stored, the
transcript is not returned, and there is no charge. Takes a dashboard session or an API
key with `voices:read`, like `/similar-by-audio`, and is rate limited per user like it.
Returns 503 when this environment has no speech recognizer or it is failing.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
client.voices.measure_audio_pace(...)
```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**request:** `typing.Union[bytes, typing.Iterator[bytes], typing.AsyncIterator[bytes]]` — The clip's raw bytes. Not multipart, not base64.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.voices.<a href="src/onepin/voices/client.py">clip_from_media</a>(...) -> ApiResponseVoiceMediaClipOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

The opening of a video's audio, as a clip for `POST /voices/similar-by-audio`.

`POST /voices/similar-by-audio` and `POST /voices/audio-pace` take a clip as the raw
request body, at most 5 MB. A phone video is hundreds of MB and a MOV is not a format
either reads, so a video goes this way instead: create a `media` upload
(`POST /uploads`, `category: media`: mp4, mov, webm, m4a, mp3 or wav, up to 500 MB), PUT
the file to its `upload_url`, do NOT confirm it, and send its id here. The answer is the
opening `VOICE_AUDIO_MATCH_MAX_DURATION_SECONDS` (30 s) of the recording's first audio
track as a 16 kHz mono WAV (about 1 MB at most), which those two endpoints take as is:
the same audio Quincy fingerprints and measures an attached recording from.

The audio is extracted the way Quincy extracts an attached recording (ffmpeg reads the
stored file by a signed link, so the video never passes through this API), and only the
opening is decoded however long the video is. A longer recording is cut, never refused,
and `cut` says so. Refused with a sentence the person can act on: not a video or
recording (415), no sound in it or under a second of it (422), taking too long to read
(504).

**The video is read once and deleted**, upload row and stored file alike, whether the
extraction worked or was refused, so the same `upload_id` cannot be sent twice (as with
any deleted upload, storage keeps the deleted bytes recoverable for its version-retention
window). One answer keeps it: 400, the file has not been PUT yet, so PUT it and send the
same id again. A 504 deletes it like any other refusal; upload the video again to retry.
Nothing else is stored and there is no charge.
Takes a dashboard session or an API key with `voices:read`, like `/similar-by-audio`, and
is rate limited per user like it.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.voices.clip_from_media(
    upload_id="upload_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**upload_id:** `str` — The `id` of a `media` upload (`POST /uploads` with `category: media`) whose bytes were PUT to its `upload_url` and which was NOT confirmed. It is read once and deleted.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.voices.<a href="src/onepin/voices/client.py">get</a>(...) -> ApiResponseVoiceOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Fetch a single voice by its ID.

Returns both platform (system-wide) voices and voices that belong to the
caller's workspace. Returns 404 when the voice does not exist, is not
accessible to the caller's workspace, or is a platform voice from a provider
that is not available to your account. When buying a currently offered plan
would make that provider available, the 404 carries the error code
`VOICE_PLAN_REQUIRED` instead of `NOT_FOUND`; every other miss is `NOT_FOUND`. Voices your workspace
owns stay readable regardless of provider availability. The `sample_url` field is a
time-limited presigned URL valid for 1 hour; regenerate it by calling this
endpoint again rather than caching it long-term. This endpoint sets
`Cache-Control: no-store` because the response bakes in that short-lived
presigned URL — server-side (Redis) caching still applies underneath.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.voices.get(
    voice_id="voice_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**voice_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.voices.<a href="src/onepin/voices/client.py">similar</a>(...) -> ApiListResponseVoiceSimilarOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Return voices acoustically similar to a reference voice.

Results are ranked by semantic similarity score (descending) and include the
reference voice's workspace voices and all platform voices. Each result
includes a `similarity_score` between 0 and 1. Optionally filter by one or
more `language` BCP-47 codes (repeat the parameter for OR semantics); up to
16 language values are accepted. Results are restricted to officially supported
locales on the same terms as `GET /voices`; the reference voice itself is not,
so you can ask for neighbours of a voice that no longer appears in the list.
Returns 503 when the reference voice has no embedding yet — retry after the
indicated `Retry-After` interval. Prefer this
endpoint over `GET /voices` with manual filtering when building a
"voices like this" recommendation UI.

Platform voices from providers that are not available to your account are
rejected as a reference (404; error code `VOICE_PLAN_REQUIRED` when buying an
available plan would unlock the provider, `NOT_FOUND` otherwise) and omitted from
the results; voices your workspace owns are unaffected. This endpoint sets `Cache-Control: no-store`
because the response bakes in short-lived presigned sample URLs — server-side
(Redis) caching still applies underneath for the default `limit`/`language` shape.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.voices.similar(
    voice_id="voice_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**voice_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Number of similar voices to return (1–50).
    
</dd>
</dl>

<dl>
<dd>

**language:** `typing.Optional[typing.List[str]]` — Repeat for OR, e.g. ?language=en-us&language=ko-kr
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.voices.<a href="src/onepin/voices/client.py">preview</a>(...) -> ApiResponseVoicePreviewOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Fetch ready-to-play preview audio for one voice in one language.

Returns the voice's `name`, the preview's `locale`, the `model` it was
synthesized with, its stored `content_type`, and a `sample_url` — a
time-limited presigned URL valid for 1 hour; regenerate it by calling this
endpoint again rather than caching it long-term. Pass `model` to prefer a
specific TTS model; repeat it to pass several, and the one with the best
naturalness rating in that language is preferred, then the next best, then
the newest clip among the unrated ones. The order you pass them in does not
matter. A preview from a model you did not pass is returned only when none
of yours has one. Without `model`, the preview prefers the voice's
best-rated model in that language. Either way the clip matches the one the
voice list links for the same filter.

`language` accepts a bare family (`ko`, `en`) as well as an exact locale
(`ko-kr`, `en-gb`). A bare family expands to every supported locale in it,
and which region wins is deterministic but arbitrary — so the response
echoes the `locale` actually served. Read `locale`, never the request
parameter, when labelling what the caller is hearing.

404 means no preview audio has been generated for this voice in that
locale — NOT that the voice cannot speak it. `supported_languages` on the
voice is the claim about what it can speak; `preview_locales` is the list
of locales this endpoint will succeed for. 404 is also returned when the
voice does not exist, is not accessible to the caller's workspace, or is a
platform voice from a provider that is not available to your account; the
last case carries error code `VOICE_PLAN_REQUIRED` when buying an available
plan would unlock the provider.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.voices.preview(
    voice_id="voice_id",
    language="de",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**voice_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**language:** `PreviewVoicesRequestLanguage` — BCP-47 language code, e.g. en-us, ko-kr
    
</dd>
</dl>

<dl>
<dd>

**model:** `typing.Optional[PreviewVoicesRequestModel]` — TTS model id(s) to prefer, e.g. sonic-2. Repeat to pass several (?model=sonic-2&model=eleven_v3): the one with the best naturalness rating in the requested language is preferred.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.voices.<a href="src/onepin/voices/client.py">favorite_voice</a>(...) -> ApiResponseVoiceOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Add a voice to the current workspace's favorites.

The response is a full `VoiceOut` and is narrowed exactly as `GET /voices/{voice_id}`
is, so favoriting a voice never reveals locales the read endpoints hide. Note that
favoriting a platform voice with no official locale succeeds but that voice will
not appear under `?favorites_only=true`, which applies the same list restriction.

Favorites are workspace-scoped, not per-user: all members of the workspace
see the same favorited set. Idempotent — favoriting a voice that is already
favorited succeeds without error. Returns the voice with `is_favorite=true`.
Requires the caller to have at least editor role in the workspace. Returns
404 for a platform voice from a provider that is not available to your
account (error code `VOICE_PLAN_REQUIRED` when buying an available plan would
unlock it); voices your workspace owns can always be favorited.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.voices.favorite_voice(
    voice_id="voice_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**voice_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.voices.<a href="src/onepin/voices/client.py">unfavorite_voice</a>(...) -> ApiResponseDict</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Remove a voice from the current workspace's favorites.

Idempotent — removing a voice that is not currently favorited succeeds
without error. Requires the caller to have at least editor role in the
workspace.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.voices.unfavorite_voice(
    voice_id="voice_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**voice_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## workspace
<details><summary><code>client.workspace.<a href="src/onepin/workspace/client.py">get_workspace_settings</a>(...) -> ApiResponseWorkspaceSettingsOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Return workspace-level settings for the specified workspace.

Currently exposes `default_language` (the locale used as the default for
new workflow nodes) and `theme` (the workspace's display color theme).
Settings are workspace-scoped: all members of the workspace share the
same values. Per-user preferences (e.g. personal dark mode) are outside
the scope of this endpoint.

If settings have not yet been explicitly configured for the workspace,
defaults are returned (and persisted) on first access.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspace.get_workspace_settings(
    ws_id="ws_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**ws_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## workspace-members
<details><summary><code>client.workspace_members.<a href="src/onepin/workspace_members/client.py">list_members</a>(...) -> ApiListResponseWorkspaceMemberOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

List active members and pending invites for a workspace.

Returns a unified list combining confirmed members (status `active`) and
outstanding invites that have not yet been accepted or revoked (status
`invited`). Pending invites appear with `user_id: null` and only the
`email` and `role` fields populated.

The list is sorted: the requesting user appears first, then admins by
join date, then other members by join date. No pagination — the full
roster is returned in a single response.

Roles:
- `admin`: can manage members, invites, workspace settings, and all content.
- `editor`: can create, edit, and run workflows; cannot manage members.
- `viewer`: read-only access to workspace content and run history.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspace_members.list_members(
    ws_id="ws_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**ws_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspace_members.<a href="src/onepin/workspace_members/client.py">create_invite</a>(...) -> ApiResponseWorkspaceInviteOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Invite a user to the workspace by email. Admin only.

Creates a pending invite and sends an invitation email to the specified
address. The invitee does not need to have an existing account — they can
sign up after receiving the invite. The invite includes a role
(`admin`, `editor`, or `viewer`) that the invitee will receive upon
accepting.

Invites expire after 14 days. Only one pending invite per email address
per workspace is allowed at a time; re-inviting the same address while a
pending invite exists returns 409. Inviting an address that already
belongs to an active member also returns 409.

The invitee's role can be updated before acceptance via
`PATCH /workspaces/{ws_id}/invites/{invite_id}`, or the invite can be
cancelled via `DELETE /workspaces/{ws_id}/invites/{invite_id}`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspace_members.create_invite(
    ws_id="ws_id",
    email="email",
    role="admin",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**ws_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**email:** `str` — Email address to invite. Normalized to lowercase. Returns 409 if this address is already an active member or has a pending invite.
    
</dd>
</dl>

<dl>
<dd>

**role:** `WorkspaceRole` — Role to grant when the invite is accepted: `admin`, `editor`, or `viewer`.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspace_members.<a href="src/onepin/workspace_members/client.py">remove_member</a>(...) -> ApiResponseDict</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Remove an active member from the workspace. Admin only.

The removed member immediately loses access to all workspace resources,
including through API keys: every key they created in this workspace is
revoked. They receive an email notification informing them they have been
removed.

Two protections prevent accidental lockouts:
- The workspace owner cannot be removed.
- The last remaining admin cannot be removed (returns 409).

Removing a member does not affect their account or other workspaces. To
block an invited but not-yet-accepted user instead, revoke the invite via
`DELETE /workspaces/{ws_id}/invites/{invite_id}`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspace_members.remove_member(
    ws_id="ws_id",
    member_id="member_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**ws_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**member_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspace_members.<a href="src/onepin/workspace_members/client.py">update_member_role</a>(...) -> ApiResponseDict</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Change a workspace member's role. Admin only.

Updates the role of an active member to `admin`, `editor`, or `viewer`.
The operation is idempotent — setting a member to their current role
succeeds silently (no error, no duplicate email notification).

Two protections prevent accidental lockouts:
- The workspace owner's role cannot be changed.
- The last remaining admin cannot be demoted (returns 409).

When the role actually changes, the affected member receives an email
notification describing their new permissions.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspace_members.update_member_role(
    ws_id="ws_id",
    member_id="member_id",
    role="admin",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**ws_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**member_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request:** `WorkspaceMemberRoleUpdate` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspace_members.<a href="src/onepin/workspace_members/client.py">revoke_invite</a>(...) -> ApiResponseDict</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Cancel a pending invite so the invitee can no longer accept it. Admin only.

The invite token is invalidated immediately. If the invitee attempts to
accept after revocation, they receive a 410 Gone. The invite is removed
from the pending list returned by `GET /workspaces/{ws_id}/members`.

Revoking an invite that is already accepted, revoked, or expired returns
404. To remove an already-accepted member, use
`DELETE /workspaces/{ws_id}/members/{member_id}`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspace_members.revoke_invite(
    ws_id="ws_id",
    invite_id="invite_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**ws_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**invite_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspace_members.<a href="src/onepin/workspace_members/client.py">update_invite_role</a>(...) -> ApiResponseWorkspaceInviteOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Change the role on a pending (not yet accepted) invite. Admin only.

Updates the role the invitee will receive when they accept. Only pending
invites can be updated — attempting to update an accepted, revoked, or
expired invite returns 409. The invitee is not notified of the role
change; the updated role takes effect when they accept.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspace_members.update_invite_role(
    ws_id="ws_id",
    invite_id="invite_id",
    role="admin",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**ws_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**invite_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request:** `WorkspaceMemberRoleUpdate` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspace_members.<a href="src/onepin/workspace_members/client.py">accept_invite</a>(...) -> ApiResponseDict</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Accept a workspace invite using the token from the invitation email.

The `token` path parameter comes from the invitation link sent to the
invitee's email. The caller must be authenticated and their verified email
address must match the address the invite was sent to (403 if it does not).

On success the caller is added to the workspace with the role specified in
the invite, and `workspace_id` is returned so the caller can immediately
begin using that workspace. If the caller is already a member of the
workspace (e.g. accepted via a different device), the accept is idempotent
and returns the same `workspace_id`.

Error cases (all return 410 Gone):
- Invite already accepted.
- Invite was revoked by an admin.
- Invite has expired (14-day TTL from creation).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspace_members.accept_invite(
    token="token",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**token:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## workspaces
<details><summary><code>client.workspaces.<a href="src/onepin/workspaces/client.py">list_workspaces</a>(...) -> ApiListResponseWorkspaceOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

List all workspaces the current user is a member of.

Returns workspaces where the caller has any role (admin, editor, or
viewer), including workspaces they own and workspaces they joined via
invite. Results are paginated; omits soft-deleted workspaces and the
internal system workspace.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspaces.list_workspaces()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**offset:** `typing.Optional[int]` 
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspaces.<a href="src/onepin/workspaces/client.py">create_workspace</a>(...) -> ApiResponseWorkspaceOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Create a new workspace owned by the current user.

Workspaces are the top-level container for all resources (workflows,
voices, dictionary entries, members). Every resource is scoped to exactly
one workspace via the `X-Workspace-Id` header on subsequent requests.

The authenticated user becomes the workspace owner and is automatically
added as an `admin` member. An optional `slug` (1–50 characters,
lowercase kebab-case) can be supplied for a human-readable workspace
identifier; if omitted, one is auto-generated from `name`. Returns 409
if the slug is already taken, 422 if the slug format is invalid or uses
a reserved word.

The number of workspaces a user may own is plan-gated. Attempting to
exceed the limit returns 402.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspaces.create_workspace(
    name="name",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**name:** `str` — Human-readable workspace name (1–200 characters, non-blank).
    
</dd>
</dl>

<dl>
<dd>

**slug:** `typing.Optional[str]` — Optional URL-safe identifier (lowercase kebab-case, 1–50 characters). Auto-generated from `name` if omitted. Returns 409 if taken, 422 if invalid or reserved.
    
</dd>
</dl>

<dl>
<dd>

**color_idx:** `typing.Optional[int]` — Index into the workspace color palette (0–6).
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspaces.<a href="src/onepin/workspaces/client.py">slug_available</a>(...) -> ApiResponseSlugAvailabilityOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Check whether a slug is available for the current workspace. Admin only.

Returns `{ available: true }` if the slug is valid, not reserved, and
not already claimed by another workspace. When unavailable, `reason`
indicates why: `invalid` (format/length), `reserved` (blocked word), or
`taken` (already in use globally). The workspace's own current slug is
self-excluded, so an admin can safely check their existing slug without
receiving `taken`.

This is an advisory point-in-time check — a concurrent `POST /workspaces`
or `PATCH /workspaces/{id}` from another session can claim the slug
between this response and the caller's write. Always handle 409
`WORKSPACE_SLUG_TAKEN` on `create_workspace` and `update_workspace`.

Requires the `X-Workspace-Id` header (the workspace being renamed) and
admin role in that workspace. Missing/invalid header returns 400; not a
member returns 404; not admin returns 403.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspaces.slug_available(
    slug="slug",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**slug:** `str` — Candidate slug; normalized (strip().lower()) before checks.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspaces.<a href="src/onepin/workspaces/client.py">get_workspace</a>(...) -> ApiResponseWorkspaceOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Fetch a single workspace by ID.

Returns the workspace if the current user is an active member (any role).
Returns 404 if the workspace does not exist, has been deleted, or the
caller is not a member — the two cases are intentionally indistinguishable
to prevent workspace enumeration.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspaces.get_workspace(
    workspace_id="workspace_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workspace_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspaces.<a href="src/onepin/workspaces/client.py">delete_workspace</a>(...) -> ApiResponseDict</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Delete a workspace and all of its resources. Owner only.

Soft-deletes the workspace and cascades to all owned resources (workflows,
voices, dictionary entries, members, etc.). The workspace and its contents
become inaccessible via the API immediately. Data is retained for the GDPR
retention period before permanent purge.

Only the workspace owner (the user who created it) can delete it; admin
members who are not the owner receive 404. Returns 404 if the workspace
does not exist or the caller is not the owner.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspaces.delete_workspace(
    workspace_id="workspace_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workspace_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspaces.<a href="src/onepin/workspaces/client.py">update_workspace</a>(...) -> ApiResponseWorkspaceOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Update a workspace's name, color palette index, and/or slug. Admin only.

All fields are optional — supply only the fields you want to change.
`slug` follows the same validation rules as on create (lowercase
kebab-case, 1–50 characters, no reserved words). Returns 409 if the new
slug is already claimed by another workspace, 422 if the slug format is
invalid or reserved. Re-setting the workspace's current slug to itself
never returns 409.

Only workspace admins may call this endpoint; other members receive 404
(same as not-found, to avoid leaking membership details to non-members).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspaces.update_workspace(
    workspace_id="workspace_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workspace_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**name:** `typing.Optional[str]` — New workspace name. Omit to leave unchanged.
    
</dd>
</dl>

<dl>
<dd>

**slug:** `typing.Optional[str]` — New slug (lowercase kebab-case, 1–50 characters). Omit to leave unchanged. Returns 409 if taken, 422 if invalid or reserved.
    
</dd>
</dl>

<dl>
<dd>

**color_idx:** `typing.Optional[int]` — New color palette index (0–6). Omit to leave unchanged.
    
</dd>
</dl>

<dl>
<dd>

**routing_price_sensitivity:** `typing.Optional[float]` — New voice-selection price/quality balance (0.0 = pure quality, 1.0 = pure price, 0.5 = balanced). Omit to leave unchanged.
    
</dd>
</dl>

<dl>
<dd>

**routing_llm_fit:** `typing.Optional[bool]` — New setting for whether automatic voice selection also weighs content fit. Omit to leave unchanged.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspaces.<a href="src/onepin/workspaces/client.py">get_workspace_plan_limits</a>(...) -> ApiResponsePlanLimits</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

The plan limits that govern THIS workspace's tier — the workspace-scoped counterpart of
``/users/me/limits``.

For a personal workspace this resolves to the owning user's plan; for an **org** workspace it
resolves to the **organization's** plan (from the org principal), or free-tier limits when the
org has no plan assigned yet. Use this instead of ``/users/me/limits`` when rendering a
workspace's plan/entitlements, so an org workspace shows the ORGANIZATION's plan rather than the
acting member's personal one. Open to any member (read); membership is existence-hidden (404).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspaces.get_workspace_plan_limits(
    workspace_id="workspace_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workspace_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspaces.<a href="src/onepin/workspaces/client.py">get_workspace_subscription</a>(...) -> ApiResponseUnionCustomerSubscriptionResponseNoneType</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

The active subscription governing THIS workspace — the workspace-scoped counterpart of
``/users/me/subscription``.

Readable by any member (existence-hidden 404 for non-members; the org-admin fallback applies).
Personal workspace → the owning user's subscription, shown **read-only** to members so the Plan
page reflects the plan that actually governs the workspace (the one its credits are billed
against), consistent with an org workspace showing the ORGANIZATION's subscription to its members.
Use this instead of ``/users/me/subscription`` when rendering a workspace's plan. This surface
exposes the plan and its lifecycle status only; payment methods and invoices stay owner/admin
gated on their own endpoints.

Stripe live-verification (which persists a confirmed-terminal subscription as ``null`` and
returns 502 ``BILLING_ERROR`` on a verification failure) runs for the **owner's own read** and
for org members (unchanged), but NOT for a personal workspace's non-owner member: a member read
is a plain local read, so a guest's page load never triggers a Stripe call or terminal
reconcile-write on the owner's subscription. (With the off-by-default ``BILLING_ACCOUNT_READS_ENABLED``
flag on, the shared resolver may still lazily materialize the owner's ``billing_accounts`` mirror
row — an idempotent local insert, not a Stripe call or a subscription write.)
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspaces.get_workspace_subscription(
    workspace_id="workspace_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workspace_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspaces.<a href="src/onepin/workspaces/client.py">get_workspace_credits</a>(...) -> ApiResponseBalanceResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Return the credit balance governing this workspace — the source the Usage/credit card reads.

Same shape as ``/users/me/credits``. For an **organization** workspace this is the organization's
shared credit pool — the balance a member's runs debit; for a **personal** workspace it is the
workspace owner's balance. Readable by any workspace member (the sensitive billing menu — payment
methods and subscription lifecycle — is gated separately). ``balance``/``remaining`` are the
spendable pool, ``used`` is consumption in the current billing period, ``plan_grant`` is the plan's
monthly allowance, and ``period_end`` is the next expected reset boundary (or null when none is
promised). For an annual subscriber this GET may perform idempotent period maintenance before
returning; retries remain safe. Membership is existence-hidden (404); the org-admin fallback applies.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspaces.get_workspace_credits(
    workspace_id="workspace_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workspace_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workspaces.<a href="src/onepin/workspaces/client.py">create_workspace_org_checkout</a>(...) -> ApiResponseCheckoutResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Create a self-serve Stripe Checkout session to put THIS ORGANIZATION on a paid plan (card).

Workspace-**admin** only (403 otherwise), and only for an **org** workspace (400 for a personal
one — personal billing uses ``/billing/checkout``). The org's own Stripe Customer + subscription
are used; returns 409 if the org already has an active subscription OR a staff-assigned plan.
Enterprise (CUSTOM) plans are staff-assigned/invoice-billed, not self-serve — the two paths coexist.
``coupon_code`` is not supported for org checkout and is **rejected with 422** if supplied (never
silently dropped). Membership is existence-hidden: a non-member gets 404, not 403.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workspaces.create_workspace_org_checkout(
    workspace_id="workspace_id",
    plan_price_id="plan_price_id",
    return_url="return_url",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workspace_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**plan_price_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**return_url:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**coupon_code:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## uploads
<details><summary><code>client.uploads.<a href="src/onepin/uploads/client.py">create</a>(...) -> ApiResponseUploadCreateResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Request a presigned URL to upload a file to object storage (step 1 of 2).

The two-step upload flow:
1. `POST /uploads` — register the file and receive a short-lived `upload_url`.
   PUT your file bytes directly to that URL (do not send them to this API).
2. `POST /uploads/{id}` — confirm the upload completed and bind the file to a
   resource (e.g. a workflow). The file is moved to its final location and the
   upload record transitions from `pending` to `uploaded`.

`category` controls which file formats are accepted:
- `script` — text-based formats (txt, pdf)
- `dictionary` — pronunciation audio (mp3, wav, m4a, ogg, webm): a recording read
  once by `POST /dictionary/recognitions` (`upload_id`), then deleted; not confirmed
- `audio` — bring-your-own-audio source clips (wav, mp3, flac)

The presigned URL expires within a short window (see `upload_url` TTL in the
response). If the URL expires before the PUT completes, discard this upload
record and start over with a fresh `POST /uploads` call.

`X-Workspace-Id` is optional but recommended for workspace-scoped storage
quota tracking. API keys with a bound workspace attach automatically.

Dual-auth: Bearer JWT or API key (scope `uploads:write`).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.uploads.create(
    filename="filename",
    category="script",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**filename:** `str` — Original filename including extension (e.g. `script.txt`). Must include a file extension.
    
</dd>
</dl>

<dl>
<dd>

**category:** `UploadRequestCategory` — File category. Determines which formats are accepted: `script` for text formats (txt, pdf); `dictionary` for pronunciation audio (mp3, wav, m4a, ogg, webm); `audio` for bring-your-own-audio source clips (wav, mp3, flac); `media` for a video or audio recording to take a script and a voice from (mp4, mov, webm, m4a, mp3, wav).
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.uploads.<a href="src/onepin/uploads/client.py">put_upload_content</a>(...) -> ApiResponseUploadOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Send the file's bytes to this API instead of to the presigned URL (alternative step 1).

A substitute for the PUT to `upload_url`, not a new step: it writes the same staging
object that URL would have written, so `POST /uploads/{id}` confirms either one without
knowing which door the bytes came through. Use exactly one of the two.

Prefer the presigned URL. It uploads straight to object storage and costs this API
nothing, and it is what every client that can reach object storage should use. This
route exists for callers that **cannot** — a sandboxed agent whose network policy
permits this API's host and not the storage host. There the presigned PUT fails before
it gets any HTTP status at all, and no retry against the same URL can succeed.

Send the raw bytes as the request body with `Content-Type` set to the `content_type`
from `POST /uploads`, exactly as the presigned PUT requires — this route enforces the
same match, so a file is never stored under a format the confirm step will reject.
Not base64, not multipart. Unlike the presigned URL, this one does not expire: it
authenticates per request, so a slow upload cannot outlive its credential.

Dual-auth: Bearer JWT or API key (scope `uploads:write`).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.uploads.put_upload_content(
    upload_id="upload_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**upload_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.uploads.<a href="src/onepin/uploads/client.py">confirm</a>(...) -> ApiResponseUploadOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Confirm a completed upload and bind it to a resource (step 2 of 2).

Call this after successfully PUTting your file to the presigned URL returned
by `POST /uploads`. Provide `context_type` and `context_id` to associate the
file with an existing `workflow` or `assistant_session` resource, or with the
selected workspace for `playground`. The file is moved to its final location
and `status` transitions from `pending` to `uploaded`.

This endpoint is idempotent: if the upload was already confirmed, the current
state is returned without re-processing.

Storage quota is checked against the workspace at confirm time. If confirming
would exceed the workspace storage limit, a 402 is returned and the file
remains in its staging location (the upload record stays `pending` so you can
delete the staging file and try a smaller file).

Binding to a workspace-scoped resource requires the caller to hold at least the
`editor` role in that workspace (viewers get 403); the workspace is inferred from
the resource when `X-Workspace-Id` is omitted. Workspace membership is always
required (non-members get 404). The internal `playground` context replaces the
`editor` requirement with current platform-admin identity. An API key is held to
its owner's current role, so a key created by a viewer gets 403 like the viewer.

Dual-auth: Bearer JWT or API key (scope `uploads:write`).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.uploads.confirm(
    upload_id="upload_id",
    context_type="workflow",
    context_id="context_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**upload_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**context_type:** `UploadConfirmRequestContextType` — Type of resource this upload is being attached to: `workflow`, `playground`, `assistant_session`, or `mcp` (the MCP surface's workspace-scoped scratch space).
    
</dd>
</dl>

<dl>
<dd>

**context_id:** `str` — ID of the resource to attach this upload to. Must be an existing resource of the given `context_type` that the caller has access to.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.uploads.<a href="src/onepin/uploads/client.py">delete</a>(...) -> ApiResponseDict</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Delete an upload and its associated file.

Permanently removes the upload record and schedules the stored file for
deletion. The record is removed first; the file is cleaned up asynchronously
after the response so storage removal only happens after a successful commit.

An Audio Input run keeps its own copy of each clip it used, so deleting the upload
does not delete those copies: past runs keep playing their original recording. The
copies, and any corrected splice of them, are erased when the uploader's account is
purged (`services/gdpr.py`).

If the upload was previously confirmed against a workspace-scoped resource,
the consumed storage bytes are released back to the workspace quota, keeping
the workspace storage counter accurate.

Callers can delete uploads in any state (`pending` or `uploaded`). Deleting
a `pending` upload (e.g. after an expired presigned URL) is the correct way
to clean up an abandoned upload attempt.

Delete is owner-scoped: the lookup is limited to the caller's own uploads, so no
workspace-role gate applies — a caller can only remove their own upload, never another
member's workspace content.

Pass `if_unreferenced=true` to make the delete reference-aware: if any live
(non-deleted) workflow in the upload's workspace, or any in-flight (pending, running
or paused) run's frozen definition, still names the upload, it is retained and the
response is `{"deleted": false, "retained": "referenced"}` with no storage change;
otherwise it is deleted as above and the response is `{"deleted": true}`. Without
the flag the behavior and the empty `{}` response are unchanged.

Unlike the plain delete, the flagged path additionally requires the `editor` role in
the upload's workspace (non-members get 404, checked first; members below editor get
403), since it reads the workspace's workflow definitions and runs. An API key is held
to its owner's current role here, the same as any editor (a key created by a viewer gets
403). An upload not bound to any workspace has no role to check and is deleted as before.

Dual-auth: Bearer JWT or API key (scope `uploads:write`).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.uploads.delete(
    upload_id="upload_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**upload_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**if_unreferenced:** `typing.Optional[bool]` — When true, delete only if nothing in the upload's workspace still uses it: no live workflow and no in-flight (pending, running or paused) run references it (a `source_audio` line's `audio_upload_id` or a `source_script` node's `upload_ids`). A referenced upload is kept: nothing is deleted and no storage is released. Default false deletes unconditionally.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.uploads.<a href="src/onepin/uploads/client.py">playback</a>(...) -> ApiResponseDownloadUrlOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Get a short-lived link that plays an uploaded audio file.

The link is signed `inline`, so opening it plays the audio in a browser, and it works
as the source of an audio player. Only `audio` uploads that finished uploading can be
played. The link stops working at `expires_at`; ask again for a fresh one.

Access follows the upload's own workspace, not the `X-Workspace-Id` header: any member
of that workspace may listen, and an API key may listen to its own user's uploads in
its own workspace. An upload bound to no workspace plays only for its owner, signed in.
Any other caller, including one asking for an upload in a deleted workspace, gets 404,
the same response as an id that does not exist.

Dual-auth: Bearer JWT or API key (scope `uploads:write`).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.uploads.playback(
    upload_id="upload_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**upload_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.uploads.<a href="src/onepin/uploads/client.py">estimate_upload_transcription</a>(...) -> ApiResponseUploadTranscriptionEstimateOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

What transcribing a staged recording costs. Nothing is charged and nothing is kept.

For a recording whose words should become a script. Create a `media` upload
(`POST /uploads`, `category: media`: mp4, mov, webm, m4a, mp3 or wav), PUT the file to its
`upload_url`, do NOT confirm it, and send its id here. The recording's audio is decoded to
measure it, and `credits` is what `POST /uploads/{id}/transcription` will charge:
`credits_per_minute` per minute of audio, prorated per second, rounded up, at least 1.

Refused with a sentence the person can act on: not a video or recording (415), no sound,
under a second, or longer than the limit (422), taking too long to read (504). The first
two delete the upload, since the same file would be refused again; a 400 (the file has not
been PUT yet) and a 504 keep it.

`workflows:run` for an API key, the scope that spends credits, and the editor role in the
workspace, as for starting a run. Rate limited per user, together with the transcription.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.uploads.estimate_upload_transcription(
    upload_id="upload_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**upload_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.uploads.<a href="src/onepin/uploads/client.py">transcribe_upload</a>(...) -> ApiResponseUploadTranscriptionOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Turn what is said in a staged recording into script lines. Spends credits.

Send the same upload `GET /uploads/{id}/transcription/estimate` measured, with its
`credits` as `max_credits`. The charge is never above `max_credits`: a recording that
costs more is refused with 409 (`details` carries the price) and nothing is charged. The
workspace's credit owner pays, as for a run. A balance that cannot cover the price is a
402 before the recognizer runs, and nothing is charged.

The language is detected from the audio unless `language` names it. The recognizer's own
no-speech marks decide what is kept, so a recording with no speech in it is refused (422)
rather than returned as an empty script. **The recording is deleted once transcribed**,
upload row and stored file alike, so the same `upload_id` cannot be sent twice; it is kept
on a 402, a 409, a 503 and a 504, so the call can be repeated.

`workflows:run` for an API key and the editor role in the workspace, like the estimate.
Returns 503 when this environment has no speech recognizer or it is failing.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.uploads.transcribe_upload(
    upload_id="upload_id",
    max_credits=1,
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**upload_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**max_credits:** `int` — The most this call may charge: the `credits` from `GET /uploads/{id}/transcription/estimate`. A recording that costs more is refused with 409 and nothing is charged.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**language:** `typing.Optional[str]` — The recording's language as an ISO 639-1 code (`en`, `ko`), only when it is known. Omit it and the language is detected from the audio.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## usage
<details><summary><code>client.usage.<a href="src/onepin/usage/client.py">usage_summary</a>(...) -> ApiResponseUsageSummaryOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Return aggregated usage totals and activity chart data for the workspace.

Combines credit consumption, character and line counts, and workflow run
statistics for the requested rolling window (`range`) with a chart-ready
activity series (`activity`) bucketed by `activity_view`.

The `credits` block reflects the WORKSPACE's billing owner's billing-period
consumption — an org workspace's shared pool, or a personal workspace owner's —
when the account read-flip is enabled (else the authenticated user's own). The
sensitive billing menu (payment methods / subscription) stays owner/admin-gated
separately; this usage card is not that menu. All other aggregate fields
(characters, lines, runs, daily buckets, activity buckets) are workspace-scoped
across all members.

Date boundaries are computed in the supplied `timezone` (IANA, e.g.
`America/New_York`) so "today" and "this week" align with the caller's local
calendar. Defaults to UTC.

Use `GET /usage/by-language` for a language-level breakdown, or
`GET /usage/activity` for the event-by-event feed.

Dual-auth: Bearer JWT or API key (scope `workspace:read`).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.usage.usage_summary()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**range:** `typing.Optional[UsageSummaryApiV1UsageSummaryGetRequestRange]` — Rolling local calendar-day range.
    
</dd>
</dl>

<dl>
<dd>

**activity_view:** `typing.Optional[UsageSummaryApiV1UsageSummaryGetRequestActivityView]` — Activity chart view: daily=7 local days, weekly=12 Monday-start weeks, monthly=12 months.
    
</dd>
</dl>

<dl>
<dd>

**timezone:** `typing.Optional[str]` — IANA timezone for local day bucketing.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.usage.<a href="src/onepin/usage/client.py">usage_by_language</a>(...) -> ApiResponseUsageByLanguageOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Return workspace audio generation usage broken down by language.

Each row represents one locale with its share of total credit and character
consumption. `share` is a 0..1 fraction of workspace-wide usage for the
period; multiply by 100 for a percentage.

Period selection: supply `activity_view` to align the language rows with
the same period shown on the Usage dashboard chart (daily = last 7 local
days, weekly = last 12 Monday-start weeks, monthly = last 12 months). When
`activity_view` is provided, `range` is ignored and `range` in the response
is `null`. Omit `activity_view` to use the rolling `range` window instead.

Date boundaries are computed in the supplied `timezone` (IANA). Defaults to UTC.

Dual-auth: Bearer JWT or API key (scope `workspace:read`).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.usage.usage_by_language()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**range:** `typing.Optional[UsageByLanguageApiV1UsageByLanguageGetRequestRange]` — Rolling local calendar-day range.
    
</dd>
</dl>

<dl>
<dd>

**activity_view:** `typing.Optional[UsageByLanguageApiV1UsageByLanguageGetRequestActivityView]` — Optional activity view period to align language rows with the selected Usage tab. When supplied, range is ignored and range in the response is null.
    
</dd>
</dl>

<dl>
<dd>

**timezone:** `typing.Optional[str]` — IANA timezone for local day bucketing.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.usage.<a href="src/onepin/usage/client.py">usage_activity</a>(...) -> ApiListResponseUsageActivityOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Return the workspace activity feed as a cursor-paginated event list.

Each item represents a discrete workspace event (workflow run, voice generated,
template applied, member invited, API key created, settings changed). Events are
ordered newest-first within the requested rolling window.

Filtering:
- `type` narrows to a single action kind (e.g. `workflow_run`).
- `user_id` restricts to events triggered by a specific workspace member;
  returns 404 if the user is not a member of this workspace.
- Both filters can be combined.

Pagination: pass the `cursor` value from a previous response to retrieve the
next page. An absent or null `cursor` in the response means no further pages
exist. Page size is controlled by `limit` (1–100, default 20).

Date boundaries are computed in the supplied `timezone` (IANA). Defaults to UTC.

Dual-auth: Bearer JWT or API key (scope `workspace:read`).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.usage.usage_activity()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**range:** `typing.Optional[UsageActivityApiV1UsageActivityGetRequestRange]` — Rolling local calendar-day range.
    
</dd>
</dl>

<dl>
<dd>

**type:** `typing.Optional[UsageActivityAction]` — Filter by usage activity type.
    
</dd>
</dl>

<dl>
<dd>

**user_id:** `typing.Optional[str]` — Filter by actor user id.
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` 
    
</dd>
</dl>

<dl>
<dd>

**cursor:** `typing.Optional[str]` — Opaque pagination cursor.
    
</dd>
</dl>

<dl>
<dd>

**timezone:** `typing.Optional[str]` — IANA timezone for local day bucketing.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## users
<details><summary><code>client.users.<a href="src/onepin/users/client.py">get_my_credits</a>() -> ApiResponseBalanceResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Return the caller's current credit balance and billing period details.

`balance` is the authoritative gate value: use it to decide whether to
attempt a workflow run. `remaining` is a display alias for the same combined
monthly + lifetime-free spendable pool. `used` reflects credits consumed in the current
billing period. `plan_grant` is the total monthly credit allowance for the
caller's plan, enabling a "X / Y used" display. `period_start` is the current
credit anchor and `period_end` is the next EXPECTED credit-reset boundary
(`period_start` + 1 month), or null when no reset is promised — Free/one-time,
unanchored, a canceling/ended entitlement, or a monthly renewal whose boundary
passed without confirmed payment. `period_end` is the expected boundary, not a
guaranteed grant time: monthly credits stay gated on successful Stripe payment.
For an annual subscriber this GET may perform idempotent maintenance, granting
any due intermediate monthly credits before returning; retries remain safe.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.users.get_my_credits()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.users.<a href="src/onepin/users/client.py">get_my_plan_limits</a>() -> ApiResponsePlanLimits</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Return the plan limits that govern the caller's current tier.

Includes numeric quotas (`monthly_credits`, `concurrent_runs_per_user`,
`storage_bytes_per_workspace`, `workspaces_per_owner`) and feature flags
(`byok_enabled`, `auto_fix_enabled`). Use this endpoint to gate feature
access in your application rather than hardcoding tier names, which may
change.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.users.get_my_plan_limits()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.users.<a href="src/onepin/users/client.py">get_current_notification_preferences</a>() -> ApiResponseEmailNotificationPreferencesOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Return the caller's current email notification settings.

Each boolean field corresponds to a notification category. `true` means the
caller will receive that email; `false` means they have opted out. Use
`PATCH /me/notification-preferences` to change individual preferences.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.users.get_current_notification_preferences()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.users.<a href="src/onepin/users/client.py">update_current_notification_preferences</a>(...) -> ApiResponseEmailNotificationPreferencesOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Partially update the caller's email notification preferences.

Send only the fields you want to change; omitted fields are left unchanged.
All provided fields must be boolean — explicit `null` values are rejected
with a 422. Returns the full updated preference object.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.users.update_current_notification_preferences()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**completed_generation_email:** `typing.Optional[bool]` — Set to true to enable or false to disable completion emails. Omit to leave unchanged.
    
</dd>
</dl>

<dl>
<dd>

**failed_generation_email:** `typing.Optional[bool]` — Set to true to enable or false to disable failure emails. Omit to leave unchanged.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.users.<a href="src/onepin/users/client.py">update_current_timezone</a>(...) -> ApiResponseUserTimezoneOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Store the caller's IANA timezone, as reported by their browser.

Onepin uses it to deliver email at a sensible local hour (for example the product
update at 9am). Idempotent: sending the stored value again changes nothing. An unknown
or malformed timezone name is rejected with a 422 on the `timezone` field.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.users.update_current_timezone(
    timezone="timezone",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**timezone:** `str` — IANA timezone name, e.g. `Asia/Seoul` or `America/New_York`.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.users.<a href="src/onepin/users/client.py">list_my_templates</a>(...) -> ApiListResponseTemplateOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

List workflow templates created by the caller in the current workspace.

Returns only templates owned by the caller; templates shared by other
workspace members or platform starter templates are not included — use
`GET /api/v1/templates` for the full gallery. Supports offset-based
pagination via `offset` / `limit`. Combine `category`, `search`, and
`favorites_only` to narrow results; multiple `category` values are OR'd.

A signed-in person: a Clerk session, or the MCP connector's OAuth token
(`list_templates`); not an API key. A template saved through the connector is
private, so the gallery never lists it and this is the only list that does.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.users.list_my_templates()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**category:** `typing.Optional[typing.List[TemplateCategory]]` — Repeat for OR, e.g. ?category=media&category=creative
    
</dd>
</dl>

<dl>
<dd>

**search:** `typing.Optional[str]` — Full-text search against template name and description.
    
</dd>
</dl>

<dl>
<dd>

**sort:** `typing.Optional[ListMyTemplatesApiV1UsersMeTemplatesGetRequestSort]` — Sort order: `recent` (last updated), `name` (A–Z), or `uses` (most used).
    
</dd>
</dl>

<dl>
<dd>

**offset:** `typing.Optional[int]` — Number of results to skip for pagination.
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Maximum number of results to return (1–100).
    
</dd>
</dl>

<dl>
<dd>

**favorites_only:** `typing.Optional[bool]` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## workflows
<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">list</a>(...) -> ApiCountedListResponseWorkflowListItem</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

List workflows in the current workspace.

Returns a counted, paginated list of workflows scoped to the `X-Workspace-Id`
header. Each item includes aggregate stats (`runs_count`, `last_run_at`,
`last_run_status`, `run_status_counts`, `last_activity_at`) computed over all
runs (and, for `last_activity_at`, the chat) of that workflow.
`run_status_counts` is a per-raw-`RunStatus` map whose values sum to
`runs_count` and are NOT affected by the `status` filter below, so a collapsed
row can render an accurate per-tab total without a separate runs query.

**Status filter:** `status` narrows by the UI-derived state of the workflow's
most recent run. `completed` matches only workflows whose latest run succeeded
(completed-only), and `failed` matches only workflows whose latest run failed —
the two buckets are disjoint. A workflow whose latest run was `cancelled` matches
neither bucket and surfaces only in the unfiltered list. `running` matches a latest
run that is pending, running or paused; `active` matches pending or running only,
and `paused` matches paused only. `draft` matches workflows with no runs yet.

**Multi-sort:** `sort` and `order` are parallel query lists.
`?sort=runs_count&sort=name&order=desc&order=asc` orders primarily by
`runs_count DESC`, then by `name ASC`. When `order` has fewer entries than
`sort`, missing positions use per-field defaults (`name=asc`,
`updated_at=desc`, `runs_count=desc`, `last_activity_at=desc`). Omitting `sort` defaults to
`updated_at DESC`. A stable `id ASC` tiebreaker is always appended so
offset/limit pagination is consistent when sort keys tie.

**Member filters — two axes, both additive.** `?created_by=<user_id>,<user_id>`
narrows to workflows *created by* those members; `?touched_by=<user_id>,<user_id>`
to workflows they *created or have run*. Both OR-match across values, AND with
each other and with every other filter, and are reflected in `pagination.total`.
`GET /workflows/facets` is the option source for both (`creators` / `members`)
and lists only members the list would actually return rows for, so neither
picker can offer an option that returns an empty page.

They answer different questions and neither replaces the other. `created_by` is
ownership ("whose workflows do we need to reassign"); picking the workspace's
most prolific author returns nearly the whole list, which is not a filter.
`touched_by` is involvement — "what is this person's work here" — and it is a
UNION because both halves fail alone and in opposite directions: `created_by` is
blind to the teammate who has run forty of this workspace's workflows and
authored none, while a runs-only axis is blind to the drafts someone authored and
has never run, which where `runs_count: 0` is the norm is most of their work. The
union is also not assemblable client-side: the two halves AND rather than OR, and
merging two paged requests gives a page that is page 1 of neither with a total
that double-counts the overlap. `touched_by` ignores run status (a failed,
cancelled or pending run still means that person ran it), matching `triggered_by`
on the runs list so the two screens cannot disagree about who touched a workflow.

`ran_by` is a **deprecated alias of `touched_by`** with identical behaviour — it
no longer means runs-only. Sending both names unions their values.

**Date ranges:** two independent windows, both inclusive, both ISO 8601 with
a UTC offset required (a naive datetime returns 422), and each rejecting its
own inverted range with a 422.

- `last_run_after` / `last_run_before` filter by the time of the most recent
  run — "last used when". `last_run_at` is null until a workflow runs, so
  this window never matches a draft.
- `created_after` / `created_before` filter by the workflow's own
  `created_at` — "made when". Non-nullable, so this one does include a
  workflow made this week and not yet run.

They AND together, so asking both narrows to workflows created in one window
whose latest run falls in the other.

**Failure history:** `has_failed_run` is orthogonal to `status`. `status`
keys off the latest run only; `has_failed_run=true` matches workflows with a
`failed` run *anywhere* in their history, so a workflow whose latest run
completed still matches if an earlier run failed. It composes with the other
filters (AND). `cancelled` runs do not count as failures.

**Empty workflows:** `exclude_empty=true` hides workflows that are still
placeholder-named with no nodes, no user chat message and no runs.

`pagination.total` reflects the filtered count for the current query.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.list()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**status:** `typing.Optional[WorkflowListStatus]` — UI workflow status filter. `completed` matches workflows whose latest run succeeded (completed-only); `failed` matches failed-only — the two are disjoint. A workflow whose latest run was cancelled matches neither and appears only in the unfiltered list. `running` matches a latest run that is pending, running or paused; `active` is the same minus paused, and `paused` is paused only.
    
</dd>
</dl>

<dl>
<dd>

**search:** `typing.Optional[str]` — Case-insensitive search over name and description.
    
</dd>
</dl>

<dl>
<dd>

**sort:** `typing.Optional[typing.List[ListWorkflowsRequestSortItem]]` — Repeat for multi-sort. Pairs with `order` index-wise.
    
</dd>
</dl>

<dl>
<dd>

**order:** `typing.Optional[typing.List[ListWorkflowsRequestOrderItem]]` — Parallel to sort[]; shorter is padded with per-field defaults.
    
</dd>
</dl>

<dl>
<dd>

**created_by:** `typing.Optional[str]` — Comma-separated workspace member `user_id`s — the same ids carried by each row's `user_id` and offered, with counts, by `GET /workflows/facets`. Multiple values OR-match; the filter ANDs with every other filter here and is reflected in `pagination.total`. Empty tokens (e.g. `a,,b`) and unparseable ids return 422. A well-formed id that is not a member of this workspace is not an error — it simply matches nothing, so a shared link degrades to an empty page. Mirrors `triggered_by` on `GET /workflows/{workflow_id}/runs`.
    
</dd>
</dl>

<dl>
<dd>

**touched_by:** `typing.Optional[str]` — Comma-separated workspace member `user_id`s — keep workflows the member **created OR has at least one run on**, offered with counts by `GET /workflows/facets` as `members`. The involvement axis, beside `created_by`'s ownership axis: picking a teammate answers “what is this person's work here”, which neither half answers alone. `created_by` misses the workflows they run for months but did not author (a workflow is made once and run for months, often by someone other than its author); a runs-only axis misses the workflows they authored and have never run, which in a workspace where `runs_count: 0` is the norm is most of their work. **Run status is not considered** — a failed, cancelled or still-pending run still means that person ran it, the same rule `triggered_by` uses on the runs list. Multiple values OR-match; the two halves OR inside this axis, while the axis ANDs with every other filter here — so `created_by=A&touched_by=B` is “A's workflows that B made or has run”, which is narrower than either, not wider. Reflected in `pagination.total`. Same 422s as `created_by`, and a well-formed non-member id is an empty page, not an error. `ran_by` is a deprecated alias of this parameter; sending both unions their values.
    
</dd>
</dl>

<dl>
<dd>

**ran_by:** `typing.Optional[str]` — **Deprecated alias of `touched_by`** — identical behaviour, kept so a client that shipped against the runs-only reading keeps working without a release of its own. It now matches workflows the member CREATED or has RUN, which is WIDER than the “at least one run started by them” this name originally documented. Sending it alongside `touched_by` unions the two value lists (one parameter, two names), and a malformed value still reports `field: "ran_by"` so a 422 names what you sent. Move to `touched_by`; this name will be removed.
    
</dd>
</dl>

<dl>
<dd>

**last_run_after:** `typing.Optional[datetime.datetime]` — Filter workflows whose last_run_at is at or after this ISO datetime (ISO 8601 with UTC offset required). `last_run_at` is null until a workflow runs, so this window excludes every draft — use `created_after` for “made when”.
    
</dd>
</dl>

<dl>
<dd>

**last_run_before:** `typing.Optional[datetime.datetime]` — Filter workflows whose last_run_at is at or before this ISO datetime (ISO 8601 with UTC offset required). Excludes drafts, same as `last_run_after`.
    
</dd>
</dl>

<dl>
<dd>

**created_after:** `typing.Optional[datetime.datetime]` — Filter workflows whose own `created_at` is at or after this ISO datetime (ISO 8601 with UTC offset required). Non-nullable, so unlike `last_run_after` this window includes workflows that have never run. ANDs with the `last_run_*` pair rather than replacing it.
    
</dd>
</dl>

<dl>
<dd>

**created_before:** `typing.Optional[datetime.datetime]` — Filter workflows whose own `created_at` is at or before this ISO datetime (ISO 8601 with UTC offset required).
    
</dd>
</dl>

<dl>
<dd>

**has_failed_run:** `typing.Optional[bool]` — Filter by failure history — ORTHOGONAL to `status` (which is latest-run based). `true` returns only workflows with at least one run that ended in `failed` state anywhere in their history; a workflow whose latest run succeeded still matches if an earlier run failed. `false` returns only workflows that have never had a failed run. Composes (ANDs) with `status`/`search`/date filters. `cancelled` runs are not treated as failures.
    
</dd>
</dl>

<dl>
<dd>

**include_definition:** `typing.Optional[bool]` — Include each workflow's full `definition` graph in the response. Off by default because the graphs dominate the payload and a list view does not render them; turn it on to compare what the listed workflows do without a per-workflow GET.
    
</dd>
</dl>

<dl>
<dd>

**exclude_empty:** `typing.Optional[bool]` — Hide empty workflows: still placeholder-named, no nodes, no user message in the chat, and no runs. Any one of those ending lists the workflow again. Counted in `pagination.total`.
    
</dd>
</dl>

<dl>
<dd>

**offset:** `typing.Optional[int]` — Zero-based pagination offset.
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Maximum items to return (1–100).
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">create_workflow</a>(...) -> ApiResponseWorkflowOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Create a new workflow in the current workspace.

Validates the workflow `definition` (graph structure, node types, edge
connectivity) before persisting. Returns 422 with structured details if
the definition fails validation. Requires at least `editor` role in the
workspace; viewers cannot create workflows.

The `definition` contains a `graph` (nodes and edges) and an `execution`
block (ordered step list and execution params). Omitting `definition`
creates a workflow with an empty graph that can be edited later.

`name` is optional. Omit it to get the server-side placeholder
`"Untitled workflow"` (`name_source: "placeholder"`), which the assistant
auto-names from the first message via `POST /workflows/{id}/name/generate`.
An explicit `name` is stored as-is with `name_source: "user"`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.create_workflow()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**name:** `typing.Optional[str]` — Human-readable workflow name (1–200 characters, non-blank). Omit to create an unnamed workflow that gets a server-side placeholder and is auto-named from the first assistant message.
    
</dd>
</dl>

<dl>
<dd>

**description:** `typing.Optional[str]` — Optional description shown in the workflow list (max 5000 characters).
    
</dd>
</dl>

<dl>
<dd>

**definition:** `typing.Optional[WorkflowDefinitionInput]` — Graph and execution config. Omit to create an empty workflow.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">get_workflow_facets</a>(...) -> ApiResponseWorkflowFacetsOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Filter-bar options for the workspace's workflow list — the two member axes.

Every array is `[{user_id, user_name, workflow_count}]`, ordered `workflow_count`
DESC then `user_name` ASC (`user_id` ASC as a stable tiebreak):

- `creators` — members with at least one matching workflow they made. Feed a
  `user_id` back as `GET /workflows?created_by=`.
- `members` — members with at least one matching workflow they **made or have
  run**, counted as the size of that union: a workflow they both made and ran
  counts once, and forty runs of one workflow is still 1. So the badge equals the
  `pagination.total` of `GET /workflows?touched_by=<user_id>`.
- `runners` — **deprecated alias of `members`**, carrying the identical rows. It
  is no longer runs-only; read `members`.

`user_name` is the same string the rows resolve (see `TriggeredByOut`), so a
control and the list never name one person two ways.

**Every option is live.** Each facet is computed from the workflows themselves
under the SAME filters the list is showing, so selecting one always returns at
least one row. Populating either control from `GET /workspaces/{id}/members`
instead is the mistake this endpoint exists to prevent: a workspace has members —
a viewer, or anyone who only ever ran someone else's workflow — who have created
nothing, and every one of them would be an option that returns an empty page,
which reads as "no workflows from this person" when it means "wrong question".

**Two axes, and each facet drops its OWN axis only** (faceted search, same rule as
`GET /voices/facets`). `creators` honours every parameter here except `created_by`;
`members` honours every one except `touched_by` — and therefore except `ran_by`
too, which is the same parameter under its old name. Narrowing a dimension by its
own selection would erase every other member from that control the moment one was
picked, leaving no way back to the full set — but the *other* member filter is an
ordinary filter, so "who authored the workflows Hana has touched" and "who has
touched Hana's workflows" both stay answerable, and one request can repopulate both
pickers no matter what the table has selected. Omit everything for the unfiltered
sets.

A member is absent rather than listed with `workflow_count: 0` — this dimension
has no closed value set to grey out, unlike the voice browser's enum chips. So a
member who has created nothing is simply not in `creators`, which is exactly why
the creator axis alone cannot describe a teammate who runs this workspace's work
and authored none of it — and why `members`, not `creators`, is the array to look
a person up in.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.get_workflow_facets()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**status:** `typing.Optional[WorkflowListStatus]` — Same values and semantics as `GET /workflows`.
    
</dd>
</dl>

<dl>
<dd>

**search:** `typing.Optional[str]` — Same case-insensitive name/description search as `GET /workflows`.
    
</dd>
</dl>

<dl>
<dd>

**last_run_after:** `typing.Optional[datetime.datetime]` — Same as `GET /workflows` (ISO 8601 with UTC offset required).
    
</dd>
</dl>

<dl>
<dd>

**last_run_before:** `typing.Optional[datetime.datetime]` — Same as `GET /workflows` (ISO 8601 with UTC offset required).
    
</dd>
</dl>

<dl>
<dd>

**created_after:** `typing.Optional[datetime.datetime]` — Same as `GET /workflows` (ISO 8601 with UTC offset required).
    
</dd>
</dl>

<dl>
<dd>

**created_before:** `typing.Optional[datetime.datetime]` — Same as `GET /workflows` (ISO 8601 with UTC offset required).
    
</dd>
</dl>

<dl>
<dd>

**has_failed_run:** `typing.Optional[bool]` — Same as `GET /workflows`.
    
</dd>
</dl>

<dl>
<dd>

**exclude_empty:** `typing.Optional[bool]` — Same as `GET /workflows`. Pass the value the table is using: with it on, a member whose only workflows are empty “New chat” leftovers is not an option, because selecting them would return an empty page.
    
</dd>
</dl>

<dl>
<dd>

**created_by:** `typing.Optional[str]` — Same as `GET /workflows`. Narrows `members`/`runners` only — `creators` is the axis this value selects on, and a facet never narrows by its own selection (see the endpoint description). Send it whenever the table has a creator selected and you are repopulating the member picker.
    
</dd>
</dl>

<dl>
<dd>

**touched_by:** `typing.Optional[str]` — Same as `GET /workflows`. Narrows `creators` only, mirroring `created_by` above: `members` (and its `runners` alias) drop it, so selecting a person never collapses the member picker to that one person. Under it, `creators` answers “who authored the workflows this person has touched”.
    
</dd>
</dl>

<dl>
<dd>

**ran_by:** `typing.Optional[str]` — **Deprecated alias of `touched_by`**, here as on `GET /workflows` — same predicate, same per-array exclusion, so a client sending this name and reading `runners` behaves exactly as one sending `touched_by` and reading `members`. Sending both unions their values. Move to `touched_by`; this name will be removed.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">check_workflow_name_availability</a>(...) -> ApiResponseWorkflowNameAvailabilityOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Deprecated shim kept for the pre-auto-name web client, which gates its
create button on this call.

Workflow names are no longer unique per workspace, so this always reports
`available: true` for a name that passes the shared name policy. An invalid
name still returns 422. `exclude_id` is accepted and ignored. Removed once no
deployed client calls it.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.check_workflow_name_availability(
    name="name",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**name:** `str` — Workflow name to check (trimmed before comparison).
    
</dd>
</dl>

<dl>
<dd>

**exclude_id:** `typing.Optional[str]` — Workflow to exclude from the check — its own name then reads as available. Pass the workflow's id when validating a rename.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">get</a>(...) -> ApiResponseWorkflowOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Fetch a single workflow by ID.

Returns the full workflow including its `definition` (graph nodes/edges and
execution config), aggregate run stats, and the latest run status. The
`definition` is returned with any backwards-compatible config migrations
applied, so node configs always reflect the current schema even if the
workflow was saved with an older version.

Use `GET /workflows` to list multiple workflows without fetching their
full definitions, or `GET /workflows?include_definition=true` to list them
with the same migrated `definition` this route returns.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.get(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">update_workflow</a>(...) -> ApiResponseWorkflowOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Replace a workflow's name, description, and definition (full update).

All fields in the request body are required. The `definition` is
validated before persisting; an invalid graph returns 422. Existing runs
are not affected — each run captures a `definition_snapshot` at start
time. Requires at least `editor` role. Use `PATCH` to update only
specific fields without supplying the full definition.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient, WorkflowDefinitionInput
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.update_workflow(
    workflow_id="workflow_id",
    name="name",
    definition=WorkflowDefinitionInput(),
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**name:** `str` — Human-readable workflow name (1–200 characters, non-blank).
    
</dd>
</dl>

<dl>
<dd>

**definition:** `WorkflowDefinitionInput` — Full replacement graph and execution config. Must be valid.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**description:** `typing.Optional[str]` — Optional description (max 5000 characters). Pass null to clear.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">delete_workflow</a>(...) -> ApiResponseDict</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Delete a workflow and hide it from all list and get endpoints.

The workflow is soft-deleted: its data (including runs and their outputs)
is retained for audit and GDPR-purge purposes but is no longer accessible
via the API. Subsequent `GET`, `PUT`, `PATCH`, or run requests on the
same ID return 404. Requires at least `editor` role.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.delete_workflow(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">patch_workflow</a>(...) -> ApiResponseWorkflowOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Partially update a workflow — only supplied fields are changed.

Any combination of `name`, `description`, and `definition` may be
included; omitted fields are left unchanged. At least one field must be
present (empty body returns 422). If `definition` is provided it is fully
validated; an invalid graph returns 422. Requires at least `editor` role.

Use `PUT` when replacing the full workflow definition in one operation.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.patch_workflow(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**name:** `typing.Optional[str]` — New workflow name (1–200 characters). Omit to leave unchanged.
    
</dd>
</dl>

<dl>
<dd>

**description:** `typing.Optional[str]` — New description (max 5000 characters). Omit to leave unchanged; pass null to clear.
    
</dd>
</dl>

<dl>
<dd>

**definition:** `typing.Optional[WorkflowDefinitionInput]` — Replacement graph and execution config. Omit to leave unchanged; must be valid if supplied.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">get_workflow_markdown</a>(...) -> ApiResponseWorkflowMarkdownOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Render this workflow as a markdown document.

For showing a person what a workflow is: the pipeline in execution order with
parallel steps as branches, retry loops called out on their own line, a node
table with each node's configuration, the voices, and the quality gates with
what each one does on failure.

Text only, and printable as-is on any surface including a terminal: there is
no diagram, because the pipeline section already states the graph, retry loops
included.

The rendering is server-side so every client describes a graph the same way. A
renderer in each CLI and each UI would diverge the first time a node type
shipped, and nothing would report the divergence.

`definition` is config-migrated first, exactly as `GET /workflows/{id}` returns
it, so the document never describes a node config the API no longer serves.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.get_workflow_markdown(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">list_workflow_uploads</a>(...) -> ApiListResponseUploadOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

List confirmed uploads attached to a workflow.

Returns only uploads that have been confirmed (fully transferred and
committed to the workflow), plus confirmed uploads the workflow definition's
Script Input nodes reference by id (e.g. a file attached in the assistant
chat, which stays bound to its assistant session). In-progress or abandoned
uploads are excluded. Each item includes a short-lived download URL for the
uploaded file.

Pass `category` to list just one kind of upload. The filter is applied in
the query before pagination, so a single audio clip is still returned even
when it sits behind more than `limit` script or dictionary uploads.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.list_workflow_uploads(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**offset:** `typing.Optional[int]` — Zero-based pagination offset.
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Maximum items to return (1–100).
    
</dd>
</dl>

<dl>
<dd>

**category:** `typing.Optional[ListWorkflowUploadsApiV1WorkflowsWorkflowIdUploadsGetRequestCategory]` — Restrict to one upload category (`script`, `dictionary`, or `audio`). Applied before pagination, so `limit` bounds the chosen category rather than the mixed total. Omit for all.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">get_workflow_dictionary_exclusions</a>(...) -> ApiResponseWorkflowDictionaryExclusionsOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Which of this workspace's dictionary entries this workflow will NOT apply.

The persisted answer to "all of them except this one" — the thing the phoneme injector's
`workspace_dictionary` policy (`all` / `none`) cannot say and a run-scoped `dictionary`
selection can only say for one run. Every run of this workflow that does not send its own
`dictionary` body applies every entry its script mentions EXCEPT these, and the same set is
what the assistant reports and pre-ticks its dictionary card from, so one answer comes out
of every surface.

Stored beside the definition rather than in it: entry ids inside a definition would be
published through templates and the node catalog, carrying one workspace's data into every
copy. Cloning a template therefore starts with an empty set.

Ids belonging to deleted entries are omitted (the write path refuses them, so echoing one
would hand back a payload this API would then reject). An empty list means every matching
entry applies. Membership is the whole gate; reads need the `workflows:read` scope.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.get_workflow_dictionary_exclusions(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">replace_workflow_dictionary_exclusions</a>(...) -> ApiResponseWorkflowDictionaryExclusionsOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Replace the set of dictionary entries this workflow refuses.

`entry_ids` is the COMPLETE set, so an empty list clears it and a client never has to send
a diff — read the current set from the matching `GET`, change the ticks, send the result.
The workflow's `definition` is untouched: this is a setting beside the graph, so saving it
neither moves the definition hash nor invalidates a pending run approval.

Takes effect on the NEXT run; a run already started carries its own snapshot. A run that
sends its own `dictionary` body still wins outright for that run — a caller naming its own
selection means it.

Returns 422 naming any id this workspace does not have (an id from another workspace is
indistinguishable from one that never existed), and 404 for a workflow this workspace
cannot see. Requires at least `editor` role and the `workflows:write` scope.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.replace_workflow_dictionary_exclusions(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**entry_ids:** `typing.Optional[typing.List[str]]` — Entry ids this workflow must NOT apply, even where the script says the word. The complete set — an empty list clears it. Every id must be a live entry in this workspace (422 otherwise).
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">redo_run_line</a>(...) -> ApiResponseWorkflowRunOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Regenerate ONE line of a completed run (202 Accepted).

Re-synthesizes `line_id` with the same graph, voice and settings the original run used,
then swaps the new take into that run's output and downloads. Nothing else in the run
is re-executed and nothing else is charged: the nodes upstream of the line's generator
are carried over from the original run's stored result, and only the generator onward
actually runs.

The response is a NEW run — a *redo run*, identifiable by `redo_of_run_id` and
`redo_line_id`. It bills, it can be cancelled, and it appears in the run list like any
other; what it does not do is announce itself (no completion email, no assistant run
card), because the run it belongs to already finished. Poll it with
`GET /runs/{run_id}/status` exactly as you would a normal run.

The previous take is not discarded — it stays in the line's take history alongside the
new one, which is what the Data tab renders as "Take 1 / Take 2".

A redo is charged as its own run: the original run's settled cost is never recalculated.

* 404 — unknown workflow, unknown run, a run in another workspace, or a `line_id` that
  does not appear in the run at all (a bad identifier, as distinct from the 422 below).
* 409 — the run is not `completed` yet, or a redo of this same line is already in
  flight (one *pending or running* redo per line, so a double-click is rejected rather
  than double-charged; a redo PAUSED by a provider outage releases the slot, matching
  how a paused run releases the per-workflow one).
* 422 — `line_id` names a real line of this run that carries no generated audio to
  replace: an uploaded Audio Input clip has no voice to re-run, and neither does a line
  that never produced a take.
* 402 — the billing account cannot fund the line.

Requires at least `editor` role in the workspace; viewers cannot redo a line.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.redo_run_line(
    workflow_id="workflow_id",
    run_id="run_id",
    line_id="line_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**line_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">estimate_run_line_redo</a>(...) -> ApiResponseEstimateResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Credit estimate for regenerating ONE line of a completed run — no run is created.

The price of the `POST .../lines/{line_id}/redo` above, before committing to it. Returns
the same `EstimateResponse` as `POST /runs/preview`, so a client that already renders a
cost range, `will_incur_overage` and `outcome_charges` needs nothing new to show it.

**Use this, not `/estimate` or `/runs/preview`, for a redo.** Those two price the
workflow's *current* definition and its *whole* script; a redo executes the parent run's
immutable `definition_snapshot` and speaks one line of it. A workflow edited after the run
— the normal case when one line needs redoing — makes their numbers disagree with what is
actually charged.

Read-only: no run row, no credit hold, no charge. It prices only what the redo runs: the
line's own generator and the nodes after it, in that line's language. The script, the
translation and the workflow's other languages are carried over from the run and cost
nothing. Like every estimate the figure is a ceiling, and the balance fields are redacted
unless the caller is the account that would be billed.

* 404 — unknown workflow, unknown run, a run in another workspace, or a `line_id` that
  does not appear in the run at all (`details[].reason = line_not_found_in_run`).
* 409 — the run is not `completed`, so it has no line to replace. A redo of this line
  already being in flight is deliberately NOT an error here: asking what something costs
  is a read.
* 422 — the line carries no generated audio to replace (`line_has_no_generated_take`; an
  uploaded Audio Input clip has no voice to re-run), the run is itself a redo
  (`parent_is_itself_a_redo`), or the graph takes no single script and so cannot be priced
  one line at a time (`line_not_priceable` — the redo itself still works, it just cannot be
  quoted per line). Read `details[].reason` to tell these apart, and to tell any of them
  apart from a server error.

Requires at least `editor` role and the `workflows:run` scope — the same gate as the redo
it prices, so the figure and the button it belongs to need one permission rather than two.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.estimate_run_line_redo(
    workflow_id="workflow_id",
    run_id="run_id",
    line_id="line_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**line_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">estimate_workflow</a>(...) -> ApiResponseEstimateResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Estimate the credit cost of running a workflow without creating a run.

Computes a breakdown of expected credits per node type based on the
workflow's current definition. No run is created, no credits are charged,
and no side effects occur. The optional request body accepts the same
run-scoped `script_text`/`source_language` overrides as `POST /runs`, so
an estimate that will be followed by a run with those overrides prices
the text that run will actually speak. Equivalent to `POST /runs/preview`;
prefer that path in new integrations as it is co-located with the run
lifecycle.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.estimate_workflow(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request:** `WorkflowRunStartIn` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">preview_run</a>(...) -> ApiResponseEstimateResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Dry-run credit estimate for a workflow — no run is created.

Returns a per-node-type credit breakdown based on the workflow's current
definition. No run is enqueued, no credits are charged, and the workflow
state is not modified. The optional request body accepts the same
run-scoped `script_text`/`source_language` overrides as `POST /runs`
(applied to this preview only, same as a run's snapshot) — so estimating
with a script and then running with that script prices the operation
that will actually be charged. Use this before calling `POST /runs` to
confirm the expected cost. Equivalent to `POST /estimate`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.preview_run(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request:** `WorkflowRunStartIn` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">runs_summary</a>(...) -> ApiResponseRunsSummaryOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Aggregate run statistics for a workflow over an optional date window.

Returns per-status counts (`completed`, `failed`, `cancelled`, `pending`,
`running`, `paused`) plus three derived metrics:

- `pass_rate`: `completed / (completed + failed)`. Cancelled runs are
  user-aborted, not quality failures, so they are excluded. `null` when
  there are no non-cancelled terminal runs in the window.
- `delivered_audio_ms`: total delivered-take audio in milliseconds, summed
  over completed runs.
- `average_duration_seconds`: mean *active* duration — `completed_at -
  started_at` minus paused time — over successfully completed runs only.
  `null` when no runs have completed.

**Date range:** `from` / `to` filter by `created_at`. Both must be ISO 8601
with a UTC offset; a naive datetime returns 422. An inverted range
(`from > to`) also returns 422. Omit both to aggregate over all runs.

Use `GET /runs` with `?status=` filters for individual run details; this
endpoint is best for dashboard-style health metrics.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.runs_summary(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**from:** `typing.Optional[datetime.datetime]` — Filter runs by created_at >= this ISO datetime (ISO 8601 with UTC offset required).
    
</dd>
</dl>

<dl>
<dd>

**to:** `typing.Optional[datetime.datetime]` — Filter runs by created_at <= this ISO datetime (ISO 8601 with UTC offset required).
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">get_run_facets</a>(...) -> ApiResponseRunFacetsOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Filter-bar options for this workflow's runs list — currently the triggerers.

Returns `triggerers`: `[{user_id, user_name, run_count}]` for every member with
at least one matching run, ordered `run_count` DESC then `user_name` ASC.
`user_id` is passed straight back as `?triggered_by=`, and `user_name` is the
same string each row's `triggered_by.user_name` carries, so the control and the
rows never name one person two ways.

**Every option is live**, and over the workflow's WHOLE run history rather than
one page of it. The two option sources this replaces each fail differently:
`GET /workspaces/{id}/members` lists members who have never run this workflow —
a dead option that reads as "no runs from this person" when it means "wrong
question" — while deriving the set from one `?limit=100` page of runs buys a
horizon instead, hiding anyone whose runs are all older than that.

**Accepts the list's filters, except `triggered_by` itself** (faceted search,
same rule as `GET /voices/facets`): pass the page's current `status` / `search`
/ date window and the offered set narrows with the list. The axis the facet
populates is deliberately not a parameter — narrowing by it would erase every
other member from the control the moment one was picked. Omit everything for
the unfiltered set.

`GET /workflows/{workflow_id}/runs/summary` stays the place for status counts
and health metrics; this endpoint is only the filter options.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.get_run_facets(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**status:** `typing.Optional[str]` — Same comma-separated raw RunStatus values as `GET /workflows/{workflow_id}/runs`.
    
</dd>
</dl>

<dl>
<dd>

**search:** `typing.Optional[str]` — Same three-axis search as `GET /workflows/{workflow_id}/runs`.
    
</dd>
</dl>

<dl>
<dd>

**created_after:** `typing.Optional[datetime.datetime]` — Same as the runs list (ISO 8601 with UTC offset required).
    
</dd>
</dl>

<dl>
<dd>

**created_before:** `typing.Optional[datetime.datetime]` — Same as the runs list (ISO 8601 with UTC offset required).
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">get_run_outputs</a>(...) -> ApiResponseWorkflowRunOutputsOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Fetch one logical output per sink node in a workflow run.

Every sink from the run's definition snapshot is returned in graph order,
including incomplete sinks with empty lines. Completed iterations are
unioned per sink with the latest completed value winning for duplicate
`line_id` values. Status reflects the latest attempt, so earlier completed
lines remain visible when a later attempt fails. Audio playback URLs are
short-lived and hydrated only on copied result lines.

Each sink's union is capped server-side; `truncated: true` on an output
signals that its `lines` are an incomplete prefix of the logical result.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.get_run_outputs(
    workflow_id="workflow_id",
    run_id="run_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">get_run_overview</a>(...) -> ApiResponseWorkflowRunOverviewOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Fetch server-computed overview aggregates for a workflow run.

Returns structured metric sections (e.g. audio duration totals, validation
pass rates) grouped by display section, along with per-language audio
breakdowns and per-validator scoring summaries. Also includes a
`workflow_snapshot` with the graph definition and per-node completion states.

This endpoint is best suited for a summary/results view after a run
completes. It differs from the other run sub-resources as follows:

- `GET /runs/{run_id}` — full run record including the raw definition snapshot.
- `GET /runs/{run_id}/status` — volatile status fields only; for polling.
- `GET /runs/{run_id}/steps` — lightweight per-node step log by default;
  `include_result=true` includes results and audio playback URLs.
- `GET /runs/{run_id}/outputs` — one logical result per snapshot sink node.
- `GET /runs/{run_id}/data` — paginated script+audio rows for a data table.
- `GET /runs/{run_id}/overview` (this endpoint) — pre-aggregated metrics and
  node state map for a dashboard/overview panel.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.get_run_overview(
    workflow_id="workflow_id",
    run_id="run_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">get_run_analysis</a>(...) -> ApiResponseWorkflowRunAnalysisOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Fetch delivery, quality and cost analysis for a workflow run.

Three independent blocks, each carrying its own `status` so one unavailable
block never blanks the others:

- `audio` — delivered vs replaced audio duration per locale. "Replaced"
  counts persisted non-delivered takes only; discarded takes and split-line
  concat entries are excluded so nothing is double counted.
- `validators` — one entry per validator NODE (not per kind: two validators
  of the same kind on different generators are legal and may carry different
  thresholds), with per-locale scores read from each line's DELIVERED take.
- `credits` — per-node breakdown of the run's charge, mirroring the ledger.
  Amounts are unrounded decimal STRINGS; the run-level floor and minimum are
  applied once at settlement and reported separately as `charged`, which is
  the balance debit PLUS `overage_credits` — the remainder billed against the
  next invoice when a paid plan's balance ran out mid-run.

The `run` block's `duration_ms` is ACTIVE duration — wall-clock
(`completed_at - started_at`) minus time the run spent paused — and
`paused_ms` reports that excluded paused total (POD-417).

Scores here can differ from `GET /runs/{run_id}/overview`: that endpoint
reads each line's last take and is frozen on those semantics, while this one
reads the take actually delivered. When a retry produced a worse clip and an
earlier one won, the two legitimately disagree.

Related sub-resources:

- `GET /runs/{run_id}` — full run record including the raw definition snapshot.
- `GET /runs/{run_id}/status` — volatile status fields only; for polling.
- `GET /runs/{run_id}/overview` — pre-aggregated metrics and node state map.
- `GET /runs/{run_id}/data` — paginated script+audio rows for a data table.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.get_run_analysis(
    workflow_id="workflow_id",
    run_id="run_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">get_run_data</a>(...) -> WorkflowRunDataResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Paginated script-and-audio data rows for a completed workflow run.

Returns grouped rows where each row represents one source script line.
Within each row, `cards` contain the per-language audio outputs, per-card
validation scores (word accuracy, naturalness), and short-lived audio
`playback_url` values (valid for 15 minutes).

**Filtering:**
- `search` narrows which rows are returned based on their source script text.
- `language` narrows the `cards` list within each returned row to a single
  locale. Rows with no matching cards are still returned (with empty `cards`),
  and `pagination.total` always reflects the search-filtered row count
  regardless of `language`.
- `include_dropped=true` adds rejected attempts to `cards` with
  `status="dropped"`; the default response remains delivered/generated data only.

**Pagination:** `pagination.total` is scoped to the `search` filter only.

Response includes a `partial` field indicating whether any data is still
being computed (e.g. audio not yet generated, validation not yet scored).
This endpoint sets `Cache-Control: no-store` because playback URLs are
short-lived and data may change while a run is still in progress.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.get_run_data(
    workflow_id="workflow_id",
    run_id="run_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**search:** `typing.Optional[str]` — Case-insensitive search over the source/script text of each row.
    
</dd>
</dl>

<dl>
<dd>

**language:** `typing.Optional[str]` — Exact full-locale code to filter cards within each row (e.g. `en-US`). `_` is normalized to `-`. Filtering is card-level only — rows remain visible even when all their cards are filtered out, and `pagination.total` is unaffected.
    
</dd>
</dl>

<dl>
<dd>

**include_dropped:** `typing.Optional[bool]` — Include validator-rejected audio cards reconstructed from unwired fail ports. Defaults to false so existing clients continue receiving delivered output only.
    
</dd>
</dl>

<dl>
<dd>

**offset:** `typing.Optional[int]` — Zero-based pagination offset.
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Maximum rows to return (1–100).
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">download_run</a>(...) -> ApiResponseDownloadUrlOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Create a temporary download URL for a complete workflow run export.

Returns a pre-signed URL valid for 15 minutes (`expires_at`). The artifact is
generated on first request and cached for subsequent calls; re-calling this endpoint
before expiry returns a new URL for the same cached artifact. Always check
`filename`'s extension rather than assuming one — see `format`.

With `format=zip` (default) the URL points at a ZIP archive containing all audio
output files produced by the run, one per line.

With `format=single` the run's lines are joined, in script order, into one continuous
audio file per language/output: a bare WAV when the run produced exactly one such
group, else a ZIP holding one joined file per group. Both packings are the same
paid-plan feature and the same audio; only the packing differs.

**The two are additive, not a choice.** Each is cached under its own key and neither
consumes the other, so fetching the joined file leaves the per-line ZIP exactly where it
was, and a caller may take both. Nothing about a run changes when it is joined.

**A run with nothing to join is a 400, not a 409.** `details[0].reason =
"join_nothing_to_join"` means no output in this run holds more than one line, so joining
would return the file the per-line download already has. Nothing about the run can change
that, so do not retry it — and prefer not to offer the option for such a run at all.

**Joining happens in the background.** The first call for a run starts the work and
returns 409 with `details[0].reason = "join_pending"` and `details[0].retry_after` in
seconds; poll until it returns 200 (the same retriable-409 contract this endpoint already
uses for `provenance_pending`). A run whose audio cannot be joined returns a 409 that is
NOT retriable, and remains downloadable as a ZIP in every case:

- `join_failed` — a line synthesized to silence, a take cannot be decoded, or the join
  failed repeatedly for an unrelated reason
- `join_too_long` — the run's declared duration is past what one join may take
- `join_too_large` — the joined output would be too much audio to build in one request
- `join_unsupported_run` — a take in this run does not record the sample rate and
  channel count the join needs before it can write the first frame. Every path that
  mints a take records them now, so this means the run (or, for an uploaded recording,
  the upload) predates that: re-running the workflow produces a joinable run, and
  re-uploading the clip makes an uploaded one joinable. This is the one of these
  reasons the caller can act on. `details[0].outputs` names the outputs that refused
- `join_layout_mismatch` — one output's takes do not share a sample rate and channel
  count. The join could resample them and deliberately does not: these takes came from
  one provider in one language, which does not change format between the lines of a run,
  so the difference is a fault worth reporting rather than a format to smooth over.
  Uploaded recordings are exempt, since each clip's rate is the customer's file's.
  Not retriable and not fixable by re-running; `details[0].outputs` names the outputs

**Subtitles (`format=srt` / `format=vtt`)** come with every completed run, at no extra
charge and with nothing to turn on beforehand. They show the script as written (`$1,240.50`,
not the spoken form a normalizer produced) and are timed to the audio the customer
downloads: the `single` files when the run has them, else the per-line `zip` files, one
subtitle file per audio file, same path, its own extension. One file comes back bare,
several as a ZIP. They are built from the word timings already computed after the run —
while those are still being computed this answers the retriable 409
`details[0].reason = "word_timings_pending"` with `details[0].retry_after`, and it also
passes `join_pending` / `provenance_pending` through, since the joined file they are timed
to may still be coming. Poll all three the same way. A line whose language cannot be timed
word by word still gets one subtitle for the whole line.

**`provenance_pending` is the OTHER retriable 409, and unlike every reason above it
applies to BOTH formats.** Where the deployment finalizes a run's audio before releasing
it, a just-completed run answers 409 `details[0].reason = "provenance_pending"` — carrying
`details[0].retry_after` in seconds, exactly like `join_pending` — until that finishes.
Poll it the way you poll `join_pending`; it clears on its own and needs no action from
anyone. Two things NOT to do with it: do not surface it as a hard error (it is the normal
state of a run that just ended, not a fault), and do not fall back to `format=zip` on it
— the ZIP is held by the same gate, so for that window there is no format to fall back to.
This is the one 409 here where "download the lines as separate files" is the wrong advice.

Only available for runs in `completed` status — returns 409 for runs that
are still active or ended in `failed`/`cancelled`. Returns 404 if the run
produced no audio files.

To download output from a single output node rather than the whole run,
use `GET /runs/{run_id}/nodes/{node_id}/download`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.download_run(
    workflow_id="workflow_id",
    run_id="run_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**format:** `typing.Optional[DownloadRunApiV1WorkflowsWorkflowIdRunsRunIdDownloadGetRequestFormat]` — Which packing of this run's audio to fetch. `zip` (default) is one audio file per line. `single` joins the run's lines, in script order, into one continuous audio file per language/output: a bare WAV when the run has exactly one, else a ZIP holding one joined file for each. Asking for one does not replace or consume the other; both stay available for the life of the run, so a caller may fetch either or both. `srt` / `vtt` fetch subtitles for every output, timed to the `single` files (or, for a run with nothing to join, to the `zip` files) and named after the audio they time.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">get_run_audio_url</a>(...) -> ApiResponseDownloadUrlOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Mint a fresh playback URL for one audio output of a run.

`audio_id` is the stable 16-hex output identifier embedded in run-data
card ids and carried by assistant chat `audio` parts. Presigned playback
URLs expire after 15 minutes; call this endpoint at play time to refresh
the URL by id instead of caching it or re-fetching a whole run-data page.

Returns 404 when the run has no s3-backed audio output with this id.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.get_run_audio_url(
    workflow_id="workflow_id",
    run_id="run_id",
    audio_id="audio_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**audio_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">download_run_node</a>(...) -> ApiResponseDownloadUrlOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Create a temporary download URL for a single output node's audio export.

Returns a pre-signed URL for a ZIP archive containing the audio files
produced by one specific output node within the run. Useful when a
workflow has multiple output nodes and the caller wants only one node's
results rather than the full run archive.

`node_id` must identify an output-category node in the run's definition
snapshot. Passing a node ID that belongs to a non-output node type (e.g.
an operator or validation node) returns 404. Returns 404 if the node
produced no audio files, and 409 if the run has not yet completed.

The URL is valid for 15 minutes. To download all output nodes in a single
archive, use `GET /runs/{run_id}/download` instead.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.download_run_node(
    workflow_id="workflow_id",
    run_id="run_id",
    node_id="node_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**node_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">pause_run</a>(...) -> ApiResponseWorkflowRunOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Pause an active workflow run at the next safe checkpoint.

For a running run, the current wave of parallel nodes is allowed to finish
before the run parks (in-flight work is preserved, not abandoned). For a
pending run that has not yet started, it parks immediately. The run
transitions to `paused` status once drained; during the drain period,
`status` remains `running` with `pause_requested_at` set.

The operation is idempotent: pausing an already-paused run returns it
unchanged. A paused run can be resumed via `POST /runs/{run_id}/resume`
or permanently stopped via `POST /runs/{run_id}/cancel`.

Requires at least `editor` role in the workspace; viewers cannot pause runs.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.pause_run(
    workflow_id="workflow_id",
    run_id="run_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">resume_run</a>(...) -> ApiResponseWorkflowRunOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Resume a paused workflow run from its last completed wave.

Transitions the run from `paused` back to `running` and schedules
execution to continue from where it left off — no nodes that already
completed are re-executed.

Returns 409 if the workspace already has another active run for this
workflow, or if the caller is at the concurrent-run limit. In that case
the run stays `paused` and the caller can retry later. Only runs in
`paused` status can be resumed; attempting to resume a `running`,
`completed`, `failed`, or `cancelled` run returns 409.

Requires at least `editor` role in the workspace; viewers cannot resume runs.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.resume_run(
    workflow_id="workflow_id",
    run_id="run_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">validate_workflow</a>(...) -> ApiResponseWorkflowValidateOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Validate a workflow `definition` against the FULL run-start bundle, without saving it.

Runs every gate a run start would apply — `validate_definition` (structural /
port-contract validation) plus every `preflight_definition` gate (source/output
completeness, locale routing, translator coverage) — not the narrower save-time
subset `POST /workflows` and `PUT /workflows/{id}` use. A definition that saves
cleanly can still fail every one of these; that gap is exactly what this endpoint
exists to close before a definition is ever persisted.

Always returns 200. `valid: false` with a populated `errors` list is itself a
successful answer to "is this valid?" — 422 stays reserved for a malformed request
body. A true entitlement refusal (a plan-gated node/provider the caller's plan
cannot use, `ErrorCode.FORBIDDEN`) is reported separately in `blocked`: not fixable
by editing the graph. A voice-ownership violation (unauthorized/unknown/unsupported
voice reference) is `ErrorCode.VALIDATION_ERROR` instead — an LLM fixes it the same
way it fixes any other rule, by picking a different voice/model — so it is folded
into `errors` like every other rule violation, not `blocked`.

No side effects — nothing is read from or written to the `workflows` table.
Requires at least `editor` role. Scope is `workflows:write` deliberately: a caller
who cannot create a workflow should not receive a validation result that exists
only to gate creation.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient, WorkflowDefinitionInput
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.validate_workflow(
    definition=WorkflowDefinitionInput(),
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**definition:** `WorkflowDefinitionInput` — Graph and execution config to validate. Nothing is persisted.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.<a href="src/onepin/workflows/client.py">duplicate_workflow</a>(...) -> ApiResponseWorkflowOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Create a copy of an existing workflow in the same workspace.

The new workflow inherits the source's `name` (suffixed with " (Copy)"),
`description`, `definition`, and its dictionary exclusions. Runs from the
original workflow are not copied — the duplicate starts with zero runs.
Requires at least `editor` role. Returns 201 with the new workflow on success.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.duplicate_workflow(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Workflows Runs
<details><summary><code>client.workflows.runs.<a href="src/onepin/workflows/runs/client.py">list</a>(...) -> ApiCountedListResponseWorkflowRunListItem</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

List runs for a workflow, newest first by default.

Returns a counted, paginated list of runs for the specified workflow.
Each item includes the run's status, step progress (`total_steps`,
`finished_steps`), credit usage, and the actor who triggered it.

**Status filter:** Pass `?status=completed,failed` to OR-match multiple
statuses. Values must be the raw lowercase RunStatus strings. Unknown values
or empty tokens (e.g. `a,,b`) return 422.

**Search:** One free-text box over three axes at once — the triggering user,
the run number, and the run's first script line (see `search`). In a
single-member workspace the user axis cannot distinguish anything, which is
why the other two exist.

**Member filter:** `?triggered_by=<user_id>,<user_id>` narrows to runs
started by those members. Prefer it over typing a name into `search`: a
typo in free text returns an empty list with nothing saying why.

**Date window:** `created_after` / `created_before` filter by `created_at` —
inclusive on both ends, ISO 8601 with a UTC offset required (a naive
datetime returns 422), and an inverted window also returns 422. `created_at`
deliberately rather than `started_at`/`completed_at`, which are null on
pending runs and would drop them from every window.

Every filter ANDs with the others.

**Pagination:** `pagination.total` reflects the filtered count. Sort
tiebreaks always append `id ASC` for stable offset/limit pagination.
`started_at` and `completed_at` are null on unfinished runs and sort last in
both directions, so `?sort=completed_at&order=desc` is "recently finished".

For aggregate statistics (pass rate, average duration) across all runs,
use `GET /runs/summary` instead.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.runs.list(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**offset:** `typing.Optional[int]` — Zero-based pagination offset.
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Maximum items to return (1–100).
    
</dd>
</dl>

<dl>
<dd>

**status:** `typing.Optional[str]` — Comma-separated raw RunStatus values (e.g. `completed,failed`). Values are case-sensitive lowercase: `pending`, `running`, `completed`, `failed`, `cancelled`, `paused`. Multiple values OR-match. Empty tokens (e.g. `a,,b`) and unknown values return 422.
    
</dd>
</dl>

<dl>
<dd>

**search:** `typing.Optional[str]` — Case-insensitive search, OR-matched across three axes: the triggering user's display name (falling back to email), the run number, and the run's first script line as shown in `script_first_line` (its 500-character cut, so a match is always visible on the row). The run number matches EXACTLY and only when the whole term is digits, optionally prefixed with `#` — `12` and `#12` both find run 12 and neither finds run 120.
    
</dd>
</dl>

<dl>
<dd>

**triggered_by:** `typing.Optional[str]` — Comma-separated workspace member `user_id`s — the same ids carried by each row's `triggered_by.user_id` and listed by `GET /workspaces/{workspace_id}/members`. Multiple values OR-match; the filter ANDs with `status`, `search` and the date window. Empty tokens (e.g. `a,,b`) and unparseable ids return 422. A well-formed id that is not a member of this workspace is not an error — it simply matches nothing, so a shared link degrades to an empty page.
    
</dd>
</dl>

<dl>
<dd>

**created_after:** `typing.Optional[datetime.datetime]` — Filter runs whose created_at is at or after this ISO datetime (ISO 8601 with UTC offset required).
    
</dd>
</dl>

<dl>
<dd>

**created_before:** `typing.Optional[datetime.datetime]` — Filter runs whose created_at is at or before this ISO datetime (ISO 8601 with UTC offset required).
    
</dd>
</dl>

<dl>
<dd>

**sort:** `typing.Optional[ListRunsRequestSort]` — Sort field: `created_at` | `started_at` | `completed_at` | `status`. Defaults to `created_at`. `started_at` and `completed_at` are null on unfinished runs, which sort LAST in both directions.
    
</dd>
</dl>

<dl>
<dd>

**order:** `typing.Optional[ListRunsRequestOrder]` — `asc` or `desc`. Defaults to `desc`.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.runs.<a href="src/onepin/workflows/runs/client.py">start</a>(...) -> ApiResponseWorkflowRunOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Start a new execution of a workflow (202 Accepted).

Enqueues the workflow for asynchronous execution and returns the newly
created run in `pending` or `running` status. The run progresses through
its nodes in the background; poll `GET /runs/{run_id}/status` for
lightweight progress updates, or `GET /runs/{run_id}` once to load the
immutable definition snapshot.

The optional request body supplies run-scoped inputs: `script_text`
(and optionally `source_language`) replaces the source_script text for
THIS run's snapshot only — the stored workflow definition is not
modified, so concurrent runs with different scripts cannot race.
Requires exactly one source_script node (422 otherwise).

Use `POST /runs/preview` or `POST /estimate` to compute the credit cost
before committing to an actual run — those endpoints are read-only and
incur no charges.

Returns 409 if the workspace is at its concurrent-run limit or another
run for this workflow is already active.

Requires at least `editor` role in the workspace; viewers cannot run workflows.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.runs.start(
    workflow_id="workflow_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request:** `WorkflowRunStartIn` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.runs.<a href="src/onepin/workflows/runs/client.py">get</a>(...) -> ApiResponseWorkflowRunDetailOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Fetch full detail for a single workflow run.

Returns all run fields plus `definition_snapshot` — the graph and
execution config captured at the moment the run started. The snapshot is
returned raw (no config migrations applied), so it faithfully represents
the workflow as it existed for this specific execution even if the
workflow definition has since been edited.

This is the heaviest run endpoint. For progress polling, use the lighter
`GET /runs/{run_id}/status` which omits the snapshot. For aggregated
visual metrics, use `GET /runs/{run_id}/overview`. For the per-node step
log, use `GET /runs/{run_id}/steps`; opt into full results and audio
playback URLs with `include_result=true`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.runs.get(
    workflow_id="workflow_id",
    run_id="run_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.runs.<a href="src/onepin/workflows/runs/client.py">status</a>(...) -> ApiResponseWorkflowRunStatusOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Lightweight run status for progress polling.

Returns only the volatile, frequently-changing fields: `status`, step
counts (`total_steps`, `finished_steps`), timestamps (`started_at`,
`completed_at`, `paused_at`, `pause_requested_at`), `usage_summary`,
`error`, and `has_export`. The definition snapshot is intentionally
omitted to keep response size small.

Recommended polling pattern: call `GET /runs/{run_id}` once after
starting a run to load the immutable definition snapshot and initial
metadata, then poll this endpoint until `status` reaches a terminal value
(`completed`, `failed`, or `cancelled`). `has_export` becoming `true`
signals that a download is ready via `GET /runs/{run_id}/download`.

The transient `pausing` state is observable here: `status == "running"`
with `pause_requested_at` set means a pause is in progress but the
current wave has not yet finished draining.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.runs.status(
    workflow_id="workflow_id",
    run_id="run_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.runs.<a href="src/onepin/workflows/runs/client.py">steps</a>(...) -> ApiResponseListWorkflowRunStepOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

List per-node execution steps for a workflow run.

Returns one entry per node execution attempt, ordered by execution sequence.
By default, the response is lightweight: `result` is null, `has_result`
reports whether a stored result exists, and `active_ports` is projected from
the result without loading the full JSON payload.

Set `include_result=true` to restore the full result payload. Audio results
are then hydrated with short-lived `playback_url` values (valid for 15
minutes). `node_type` and `node_id` filters combine with AND semantics.

`node_display_name` is resolved from the run's definition snapshot, so it
reflects the name the node had when the run executed. Repeated executions of
the same node share that name and are distinguished by `iteration`.

For a higher-level view with aggregated metrics (pass rates, audio duration
by language), use `GET /runs/{run_id}/overview`. For paginated, grouped
script+audio rows suitable for a data table, use `GET /runs/{run_id}/data`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.runs.steps(
    workflow_id="workflow_id",
    run_id="run_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**include_result:** `typing.Optional[bool]` — Include the full step result payload and hydrate audio playback URLs.
    
</dd>
</dl>

<dl>
<dd>

**node_type:** `typing.Optional[NodeType]` — Filter steps by node type.
    
</dd>
</dl>

<dl>
<dd>

**node_id:** `typing.Optional[str]` — Filter steps by node ID.
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.workflows.runs.<a href="src/onepin/workflows/runs/client.py">cancel</a>(...) -> ApiResponseWorkflowRunOut</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Cancel an active workflow run.

Immediately marks the run as `cancelled` and stops any further processing.
In-flight work at the current node may be abandoned mid-execution. The
operation is idempotent: cancelling an already-cancelled run returns the
run unchanged without error.

Runs already in a terminal state (`completed`, `failed`, or `cancelled`)
are returned unchanged. Concurrent terminalization is also treated as an
idempotent success; a still-active compare-and-swap loser returns 409.

Unlike `pause`, cancel is permanent — a cancelled run cannot be resumed.
Use `pause` if you intend to continue the run later.

Requires at least `editor` role in the workspace; viewers cannot cancel runs.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from onepin import OnePinClient
from onepin.environment import OnePinClientEnvironment

client = OnePinClient(
    token="<token>",
    environment=OnePinClientEnvironment.PROD,
)

client.workflows.runs.cancel(
    workflow_id="workflow_id",
    run_id="run_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**workflow_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**run_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**workspace_id:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>


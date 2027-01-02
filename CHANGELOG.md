# Changelog

What shipped, in plain words. This file did not exist until 2026-10-02: entries for v0.4.0 and
earlier were written from the tags and release notes that already existed, so they are recorded
after the fact rather than backdated to look contemporaneous. From here on, every noticeable
change ships as a release and the journal is written in the same commit as the release.

**Credit.** From 2026-10-19 every merged pull request from outside the maintainers is named here by
GitHub handle, in the entry of the release that ships it. An idea taken from a closed PR is credited
the same way and carries a `Co-authored-by` trailer for its author. Rules: [CONTRIBUTING.md](CONTRIBUTING.md).

## v0.18.1 - 2027-01-02

- **Linux onboarding runbook.** `ONBOARDING-LINUX.md` walks an agent through a Linux machine step by step, with a check after every step. Thanks @gardemia-desing (#64, for #13).
- **Portuguese trigger phrases for five starter skills.** European Portuguese phrases for secondop, tt, retro, handoff and precedent, same pattern as the Spanish ones. Thanks @gardemia-desing (#63, for #12).
- **`skills/INDEX.md` lists all 251 skills.** The index missed two skills and still said 249. Thanks @gardemia-desing (#65, for #2).
- **The skill count in the docs is written by a script, not typed.** The number of skills sits in more than twenty places across the READMEs, `llms.txt` and the onboarding files, and it was updated by hand: three times (19.10, 02.12, 19.12) a new skill shipped, the old number stayed somewhere and CI went red. `scripts/sync_doc_counts.py --write` now rewrites every stale count from `skills/*/SKILL.md` (lines marked `<!-- count-ok: history -->` keep their number). CI runs it for you: a pull request gets the rewrite in its checkout before the tests, so a new skill no longer fails the count test, and a push to master gets the rewrite committed back together with the conformance board. `tests/test_doc_counts.py` imports the same patterns and proves the repair on a toy repo.
- **`/prove-build-works` gains Step 5a, the review quorum.** Four independent verdicts from other model families (the author's family neither votes nor writes the final tests, two runs of one family are one opinion), free subscription doors first with one free retry, paid top-up only for the missing verdicts inside a pre-approved per-session cap, no recap before a fresh passing check, and a route exam by other vendors' models whenever a skill description changes.
- **`/teach-podcast` 1.1.0, December corrections.** The Russian episode is always made and explains from zero; the English episode is short (`--length short`); audio is not kept on disk, only the transcript and its digest; one home account generates everything and there is no silent fallback to spare accounts. The learner line no longer says "not an engineer".

- **The `/goblin` skill no longer depends on a file that was never shipped.** Step 1 of the skill pointed at `style-goblin-influence.md`, which lived only in the owner's notes. A public edition of that palette is now in `templates/` (measured numbers, techniques, stop-list, checklist and the prompt; the corpus texts and the collection scripts stay out). The skill (now 1.1.0) points at it, gives the URL for installs that do not include `templates/` (`npx skills add`, the plugin), falls back to its own cheat sheet when the file is missing, and its numbers are updated from the v2 measurement to v3. Thanks to @telenokpetr, who reported #57.
- Docs: stale skill counts in both READMEs and `llms.txt` now say 249, and the `second-brain-memory` listing gives the real first download (about 155 MB of software plus about 1.1 GB of model files).
- **Five starter skill descriptions trimmed to about 300 characters.** The descriptions of `secondop`, `tt`, `retro`, `handoff` and `precedent` were shortened so the German and Portuguese trigger phrases from #12 fit under the 400-character limit, with every existing trigger phrase unchanged and `CONFORMANCE.md` regenerated. Thanks to @gardemia-desing (#62). 

## v0.16.0

- New skill `/article-to-markdown`: fetch a web article by URL and convert it to clean markdown with frontmatter.


## v0.15.2 - 2026-12-12
- **`init --lang en` for an English vault scaffold.** `brain_kit.py init` takes `--lang {ru,en}` (default `ru`) and records the language in `.brain-kit.json`; on an existing vault the recorded language wins, so a second set of folders cannot appear. Thanks to @Beehtrix (#56), who fixed #51.

- **WhatsApp skills learned from production.** `whatsapp-pair` now names the honest proof of a paired device (server-signed `account` block plus non-empty `signalIdentities`; `creds.json` existing and the `registered` flag both lied to us for two weeks), and says that "another process holds the connection" means a busy rail, not an unpaired phone. `whatsapp-sync` gained four pipeline pitfalls: silent skipped steps, schedule both halves of a split chain, let a script print which groups qualify for the allow-list, loop chats in a script.

- **Spanish trigger phrases for the five starter skills.** The starter skills secondop, tt, retro, handoff and precedent can now be triggered by talking naturally in Spanish. Thanks to @gardemia-desing (#54).

## v0.15.1 - 2026-12-05

- **No more invalid escape warnings in three import engines**, with a test that compiles the sources to keep it that way. Thanks to @iyazici00 (#55), who fixed #50.
- **Footer check no longer fails on CRLF checkouts.** On Windows with `core.autocrlf=true`, `engines/insert_footer.py --check` reported every skill as stale (248 of 248) on a fresh clone. Thanks to [@AyushPaul26](https://github.com/AyushPaul26): the check now reads files with universal newlines, and a regression test covers a current CRLF footer (#52, closes #49).

- **`/tt` gets a build loop for new code.** New Step 4.7: fan out the plan to other vendor families before
  building, no feature without a test written by another model and proven red on a mutant (if no other model is reachable, the author writes the test and says so), docs inside the
  code body, and a panel rule where a proven `NOT_OK` always blocks.
- `skills/INDEX.md` lists seven skills it was missing, and `CONFORMANCE.md` is regenerated.

## v0.12.0 to v0.15.0 - 2026-11-18 to 2026-11-30

These tags were released with auto-generated notes only; recorded here after the fact, on 2026-12-05. See [the full diff](https://github.com/tonydzi/second-brain-starter-kit/compare/v0.11.3...v0.15.0).

## v0.11.3 - 2026-11-14

- **One page for every memory layer, and a prompt you can hand to your agent.** The memory docs now
  cover all four layers on one page, with an agent install prompt (`AGENT-INSTALL-PROMPT.md`) that
  states what is available versus configured, the model download size and where a provider sees
  your text. In the memory route, only layer 0 gets rules in step 6; layers 1-3 are conventions.
- **Security:** a private id was redacted from published text.
- Agent link counting now follows aliases and pins the average degree (#41).
- Docs: 404 onboarding links and an old repo name fixed, Codex support stated, the relation to
  Karpathy's LLM Wiki pattern named (#44).

## v0.11.2 - 2026-11-06

- **Security:** private ids and a colleague's name were removed from published pages.
- Install docs and `llms` pin Python 3.12 in the `sqlite-graph-memory` uvx lines, so a fresh
  install no longer picks an interpreter the package does not support.
- The existing-setup guide follows the merged guide and PyPI 0.3.5.

## v0.11.1 - 2026-11-02

**The core peer-lite skills now run on a stranger's fresh clone.** They called 13 scripts the kit did not ship, and the first attempt at shipping them passed `--help` and still died on first use. Split into four pull requests, with every review finding answered in its thread.

- **Content gates** (`slop_gate`, `platform_gate`, `vanilla_scan`, `slop_detect`): `slop_gate` failed every input because its limits module died at import. The limits now live in `skills/ai-slop/scripts/content_tiers.py`.
- **`-[id]` placeholders** in 13 lines of tracked code crashed at import. They are now `0`, and a test goes red on that shape in any tracked `.py`.
- **`machine_stamp`, `paragraph_lint`:** JSON and notebooks are never corrupted, prose named `Machine:` is not a stamp, an invented node is "cannot judge" without a registry.
- **`tg_doorbell` and the bus scripts:** the human sender comes from `TG_DOORBELL_HUMAN`, the ack token stays out of the process list, doors work on Mac and Linux and outlive the tick. `quarantine_watch.py` still needs `deploy_lib`, which the kit does not ship.
- **`brain_kit`:** the privacy boundary is judged by active rules for the full set, and `fix` keeps the recorded owner.
- **five-whys, llms:** script roots compare by path component, `gaps` runs on a fresh install, transcript events keep their own day.
- Skill counts and `CONFORMANCE.md` follow the shelf again (235).

## v0.10.1 - 2026-10-31

**The skill count can no longer lie quietly.** It was typed by hand into more than twenty places, and
every new skill updated some of them and left the rest: on 19.10 seven files still said 100 on a
232-skill shelf, and by 26.10 AGENTS.md, HANDOVER.md, both onboarding runbooks, docs/PATHS.md and
engines/README.md said 100, 101 or 261 on 234. New `tests/test_doc_counts.py` fails CI when a doc
states a skill count the shelf does not have, and when README.md, README.ru.md and `llms.txt` list
different "Start here" skills. Where the number was not needed it is gone; two lines that describe
the past keep their old number with a `<!-- count-ok: history -->` marker.

**Also in this release.** The OSINT skills now ship the `ETHICS.md` they link to plus the upstream MIT notice, CI fails when a scrubber placeholder lands inside a link, a credit gate and a dash lint run on every PR, and the README contact links the publish scrubber had broken are restored.

## v0.10.0 - 2026-10-24

**First outside contributions, all three merged.** Thanks to [@slopgobblercobbler](https://github.com/slopgobblercobbler): the Gemini CLI
install command had a scrubbed package name (#17, closes #11), the "Start here" block of
`README.ru.md` is now in Russian (#18, closes #15), and a Windows and PowerShell setup guide landed
as [`docs/windows-setup.md`](docs/windows-setup.md) (#19).

**A way to join that does not need our permission.** New [`PLATFORMS.md`](PLATFORMS.md): one row per
agent or system the shelf should run on (8 agents, Windows, macOS on Intel), each with an owner who
uses it daily and pastes real output after changes. Claude Code is ours; the other 9 rows are open.
New [`CONTRIBUTING.md`](CONTRIBUTING.md) with the credit rules above and the "commands and output,
not conclusions" testing block, plus two issue forms: claim a platform, and report a run on one.

**Memory you can switch on, and a page for robots.** New opt-in plugin `second-brain-memory` in the
same marketplace: it registers the [sqlite-graph-memory](https://github.com/tonydzi/sqlite-graph-memory)
MCP server (`sgm-mcp`, pinned to `>=0.3.1,<0.4`) and asks for one setting, your index folder. It is a
separate plugin because a plugin's stdio server starts in every session and the embeddings stack is
about 2 GB. Checked on a two-note index: `memory_recall` returned the note with a unique token, and the
same call on an empty index came back as an error. New [`llms.txt`](llms.txt) (one page for LLM readers)
and [`RED-PROOF.md`](RED-PROOF.md) (a drop-in rule: a check counts only after you saw it fail). The README now says the real skill count instead of 100: 234 since `/loop` and `/restart` were added.

**Hand-written notes stay yours, and night runs leave a trail.** A note with `maintained_by: human`
in frontmatter is never rewritten: with the owner in the session an agent may only append links and
questions, and an unattended run writes nothing into it and lists the links it would have added. The
concept template asks which kind of note you are creating (no answer means `human`) and gains an
`updated` date and a Position / Contested / Superseded section, so a disagreement is kept with dates
and sources instead of overwritten. `obsidian-ingest` now does a dry-run first, commits its result
with an `ingest ` prefix, and ends with one fixed receipt that is rule 8's report line for line;
`dedup` dry-runs the merge plan. New [`agents/`](docs/SUBAGENTS.md): reviewer, curator and
graph-analyst, read-only by design, with a test that fails if one gains a write tool. New
[`docs/SCHEDULED-RUNS.md`](docs/SCHEDULED-RUNS.md): every unattended run leaves a log line, one
commit and one line to the owner, plus a watchdog on the age of the last run commit. Ideas picked up
from [undefined-ui/second-brain-os](https://github.com/undefined-ui/second-brain-os) (MIT), our own
wording. (#21)

## v0.9.0 - 2026-10-16

**A way in for someone who just wants to try it.** New `lite/` folder and `ONBOARDING-LITE.md`:
a receive-only mode for first-time users. It is a small library, not the full kit: a short set of
rules, one first task with a way to check the result, and four plain-text skills (`lite-plan`,
`lite-recall`, `lite-check`, `lite-handoff`) that work in Claude Code or Codex. No scripts, no
dependencies, no network service. The user's own results go to a folder they choose outside the kit.

Be clear about what "receive-only" means: it is a working agreement written into the rules, not a
file-system lock. Nothing here stops an agent from writing where it can; the rules tell it not to.
The route has not yet been tried by a real first-time user, so treat the wording as a draft.
Also: the onboarding route now matches the directories that actually ship (#5).

## v0.8.1 - 2026-10-12

Refreshed 10 skills to their current working versions (bodies only, catalog descriptions kept): rep-reply, pr-reply, contrib-watch, share-fix, issue-match, release-slice, outbound-gate, taste-check, slot, hk. Leak-scan: 0 FAIL.

## v0.6.0 - 2026-10-03

**The v0.5.0 onboarding commit had quietly undone the catalog grooming. This release puts it back.**

- **The 100 groomed skills are groomed again.** Commit 2784cb2 overwrote them with raw working copies: English descriptions and `license: MIT` were gone and every CTA footer was stripped. The groomed SKILL.md files from v0.3.0 are restored, with the later mailbox and chat-id scrubs re-applied, and the footer is back on every skill.
- **The scrubber had eaten ordinary words.** A name list ran as a substring filter, so `battle-tested`, `img.shields.io` (every README badge), and Python variables such as `paras`, `chan` and `dele` became `[человек]`. One engine no longer compiled and others would have hit a NameError at runtime. 146 lines across 35 files are restored; real-name scrubs are left as they were. Every tracked `.py` compiles again.
- **The footer template itself was scrubbed** (`wa.me/[id]`, `X [[аккаунт]]`). It is fixed, so the contact links work again.
- **Not ours, so out:** the vendored `gstack` skills (careful, freeze, guard, skillify, unfreeze) and 17 machine-local `local-*` skills that should never have left the fleet.
- **New skill: `/continue`**, which drives the current task to a verified result instead of stopping at a plausible report.
- **141 raw imports** stay public (secret-scan clean) and are listed separately in `skills/INDEX.md`. A nightly routine grooms about ten a night.

## v0.5.0 - 2026-10-02

**A stranger's machine can now install this kit, and the kit no longer carries our accounts.**

- **Onboarding is one link.** A new machine gets a single entry point and the agent does the rest:
  a Windows runbook alongside the hardened Mac one, and a family-node overlay for the case where
  the person at the keyboard is not an operator and should get a data-only setup rather than the
  full fleet rights.
- **Three findings from an outside review closed.** The family-onboarding path was reviewed by a
  second model (grok) and the three holes it found are fixed rather than argued with.
- **Our mailboxes are gone from the defaults.** Seventy occurrences of two personal Gmail
  addresses across 28 files, in skill docs that named which mailbox a rail uses and in the
  application tooling that held them as literal defaults, are now `example.com` placeholders of
  the same shape. Cloning the kit used to hand you our accounts; now it hands you a placeholder
  that tells you to set your own.
- **The published secret-gate sample was repaired, and its fixtures stopped being a leak.** Real
  infrastructure addresses had travelled inside the gate's own `must_catch` fixtures, and a blind
  scrub of that file had broken the gate it was cleaning. Fixtures are now documentation values of
  the same shape (RFC 5737 for IPv4), so the test still goes red the same way, and the gate file is
  exempt from in-place scrubbing.
- **Job-pipeline data dropped.** Application specs that were personal working data, not kit
  material, are out of the repository.
- **`tools/crm_schema_kit.py`** ships the CRM schema as a standalone piece.

## v0.4.0 - 2026-09-20

The Gemini CLI install path, and an English version of the seed. Recorded after the fact from the
release notes.

## v0.3.0 and earlier

Vendored skill set, bible extract and engine scripts, each published as a sanitised summary rather
than a mirror of the private original. Recorded after the fact from tags.

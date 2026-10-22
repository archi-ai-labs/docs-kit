# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and versions live in `.claude-plugin/plugin.json` (the single source of truth
for the plugin version — the renderer stamps it into every generated page).

## [0.46.0] — 2026-10-22

An executor's title starts with where it runs instead of the word `executor`, and
a repo whose folder name is long gets asked for a short name to lead every session
title.

### Changed — the executor title and the name in front of every title (FEEDBACK-011, issue #7)

A repo running crew reported that the sidebar cut its session titles, and that
the cut fell on the state word, the one field a user scans to see whether a
ticket is done. Two parts of every title were fixed by the kit: the repo folder
name, and in executor titles the word `executor`, although the place field
(`e1`, `main`) already says the same thing because no other hat has a place. The
reporter's planner retitled itself by hand and took a title-nag warning on every
turn, and its executors went back to the long form at step 0.

Measured on the last title of every executor session in the 0.42 grammar on one
machine, 44 sessions in four repos:

| Repo | n | Median length | Without `executor` | With `title_name` | State word starts at |
|---|---|---|---|---|---|
| long-wave-finder | 30 | 57 | 46 | 33 (`LWF`) | char 50 → 26 |
| agentic-ai | 7 | 52 | 41 | — | char 44 → 33 |
| lop-hoc-zalo | 4 | 53 | 42 | — | char 46 → 35 |
| docs-kit-sandbox | 3 | 57 | 46 | — | char 50 → 39 |

| Where | Now |
|---|---|
| executor title | `<name> · <e<k>\|main> · b<nnn> · [<subject> ·] [<first>→<last> ·] <state>`, in every crew repo: `myapp · e1 · b157 · d009 · processing`. A chip whose tree is not picked yet is `e?` |
| `crew.title_name` | absent means the folder name, so a repo without it changes only its executor titles. It replaces the folder name in session titles (`crew name`, `--want`) and nowhere else: trees (`<repo>-e<k>`), the state dir (`<repo>-crew`), `--group`, the board header and the report heading keep the folder. Valid: 1–10 characters (counted as characters, so ten `ắ` pass), one line, no `·`, no outer spaces — or exactly the folder name, which is how "keep the long name" is recorded. Anything else falls back to the folder with `[name:title_name]` on stderr, because `--want` hands its stdout to the Stop hook verbatim. Not a knob |
| asking for it | `scripts/crew_title_name.py` reports `ask <folder> <proposal>` only for a folder name longer than 10 characters, proposing its initials (`long-wave-finder` → `LWF`), and `--set` writes the answer after the same rule. crew-init asks it as interview question 7 and writes it in step 3; crew-update step 7 offers it once to a repo without the key. Any answer is written, "keep" as the folder name, so the offer never comes back |
| title-nag | reads a place followed by a ticket (`e<k>`, `e?` or `main`, then `b<nnn>`) as the executor before it tries a role. Before this, `e2` failed the role pattern on its digit and `main` named no role file, so both would have been silent. A 0.42–0.45 executor title still reads as the role `executor` and gets one nag that says "grammar before 0.46.0"; a title still on the folder name after the key is set gets one nag onto the new name |
| sidebar groups | `--group` keeps the folder name. A group is found by its exact name and every group made so far carries the folder name, so a short name there would leave new sessions outside them. The first Decision on #7 had each repo rename its groups by hand; it was reversed before release, and no group has to be renamed |
| docs | EXECUTION §1 naming row, §5 (why 0.46.0 drops the role word for executors, and why groups keep the folder), §8 title-nag, §9 the key; `roles.md`, `planner.md` (chip titles), `executor.md`, `tickets.md`, `tester.md`, `devops.md`, `setup.md` («Tên ngắn cho title phiên»), the CLAUDE.md crew snippet; crew-init step 2/3, crew-update step 7 |

Sixteen new checks in `crew_test.sh` (265 → 281). Nine fail with 0.45.0's `crew`
and title-nag: an `e2` and an `e?` executor title are nagged; a 0.42 executor
title is carried over; the key leads hat and executor titles; trees and the state
dir keep the folder while a tree still names itself; a folder-name title is nagged
onto the key; a value with `·` and an 11-character value fall back on stderr; and
`crew` and `crew_title_name.py` give the same verdict on eleven edge values,
because the rule has to live in both (the stamped `crew` cannot import the
plugin). Four test `crew_title_name.py` itself: the 10-character threshold and the
initials, `--set` refusing a repo with no crew key and an 11-character value, and
"keep" written as the folder name without touching other keys. Three guard
promises that hold on both versions: a plain `<name> · main · <words>` title stays
silent; `--group` keeps the folder name (red on this release's first draft, which
printed the key there); and the folder name as a value is quiet.

Stamped repos pick it up through `crew-update`, which then offers to refresh the
crew block of `CLAUDE.md` (step 6) because the block spells the executor title,
and offers a short name when the folder name is longer than 10 characters
(step 7). Every live executor session gets one title-nag into the new grammar,
and every live session one more onto the short name once it is set. Sidebar
groups stay as they are.

## [0.45.0] — 2026-10-01

The planner splits tickets by how hard the work is, not by how many files it
touches. Easy work stays one ticket per repo however large it is; only hard work
is cut into slices, and a cut of two or more tickets must chain them with
`after_ref`.

### Changed — the split rule (`S > 6`, `C ≥ 3`, more than one layer)

The old rule rested on one data point from the origin repo. It was measured on
421 tickets that one crew repo with four nested repos cut in September 2026.
The baseline is 18 tickets in 100 that hit trouble: redone after reporting done,
stopped mid-way to ask, or followed by a fix ticket.

| Grouping | Trouble per 100 |
|---|---|
| Declared S ≤ 6 / S > 6 | 19 / 17 |
| Real files 0–6 / 7–12 / 13–25 / ≥ 26 | 19 / 17 / 20 / 16 |
| Cut-time score 0–1 / 2 / ≥ 3 | 13 / 22 / 34 |

File count predicts nothing, and the planners there had already stopped using it:
0 of 148 splits cited `S > 6`, while 194 tickets declared more than 6 files and
stayed whole. The cut-time score is the old `C` questions with one swap: one
point per extra technical layer (max 2), one for a contract change, one for
needing a Decision (in place of "depends on an unfinished ticket", which is what
`after_ref` is for), one for needing a `crew.resources` lock.

The measured cost ran the other way from what the old rule guarded against.
Twenty-eight mostly-easy jobs were cut into 187 tickets and 188 PRs where one
ticket per repo needed 48. In one comment clean-up, the repo done as a single
ticket finished 69 files in 0.9 h with one merge round, and the repo cut into
eleven tickets took 11.1 h and seven merge rounds for 315 files. Quality gave no
reason for the cutting: easy tickets inside those over-cut groups hit trouble 4
times in 100.

`templates/crew/docs/tickets.md` replaces «Chẻ nếu» with «Chẻ phiếu theo độ khó»:
the four questions, a table that maps 0–1 / 2 / ≥ 3 to one ticket per repo / one
ticket per request / slices chained by `after_ref`, and five checks before any
cut of two or more tickets: the boundary is a slice of the request; every
dependency carries `after_ref` (1 of 145 did); no two parallel tickets touch the
same file or the same shared counter line; each «Xong khi» runs alone; no ticket
is ≤ 2 files or ≤ 10 lines. An explicit order from the repo owner to split for speed still wins, and
the planner copies it into the ticket.

The same rule now reads the same in `commands/planner.md` step 3, `setup.md`, the
brief skill's FAST row, `references/issue-capture.md` and EXECUTION §6. The
cut-points move only when the repo owner approves them with a month of numbers,
so `commands/steward.md` drops the split threshold from the knobs the steward
tunes from `log.tsv`. The `SIZE` line in `crew done` is unchanged; its comment
now says it measures the estimate only. EXECUTION §10 closes two gaps carried
from the origin repo: the threshold on one data point, and the missing data on
tickets that span two layers (48 of 421 scored 23 per 100 against 17 for one
layer — one point of difficulty, not a split on its own).

Stamped repos pick it up through `crew-update`. A repo that had already edited
its own split section will see `review :` for `tickets.md` and `planner.md`.

## [0.44.2] — 2026-09-30

A subject planner no longer tears down its sidebar group on its own when the last
ticket closes; it reports that the group can go and waits for the user to say so.

### Fixed — the subject group vanished before the user read the result (FEEDBACK-003)

`planner.md` "Khi chủ đề xong" told the planner to move the group's sessions back
to the project group and delete the subject group as soon as every ticket was
`done`, and leaned on the app's confirmation dialog to give the user a say. In a
real run on 2026-09-30 the user only asked "Đã xong chưa", and the planner moved
two sessions and deleted the group in the same answer. The session ran in auto
mode, where that dialog never appears, and bypass mode behaves the same, so the
safety net was missing in exactly the long-running sessions. Nothing was lost,
but the group is where the user goes back to read the whole subject, and it took
two more turns to learn the app had not done it.

The rule now says: when the subject is done, report that the group can be
cleaned up with the number of sessions that would move, and stop. The move and
the delete run only on an explicit order in the planner session, for example
`dọn nhóm`; a progress question is not one. `roles.md` gains one line saying the
same. Stamped repos pick it up through `crew-update`.

## [0.44.1] — 2026-09-27

`crew-update` now offers to refresh the crew block of `CLAUDE.md`, the one stamped
file nothing ever refreshed, and the README says how to upgrade a repo in four
steps.

### Fixed — the crew block of `CLAUDE.md` stayed at the version crew-init wrote

crew-init appends `templates/crew/claude-md-crew-snippet.md` between two markers,
once. crew-update re-stamped `scripts/crew`, the role files and `.claude/crew/`,
and never read `CLAUDE.md`; docs-upgrade refreshes only the docs block. The crew
block is loaded into every session of a crew repo, and on 2026-09-27 all four
crew repos of one machine still carried the block of 0.39.0: a title grammar
ending in `· crew/executor` and "one ticket, one branch, one session", three
releases after 0.41.0 and 0.42.0 changed both.

| Where | Now |
|---|---|
| `scripts/crew_snippet.py` | reports `SNIPPET current`, `stale <now> <kit>`, `absent` or `broken`; `--apply` replaces the text between the two markers and no other byte. A repo without markers declined the block at crew-init and never gets one; unpaired or repeated markers are left alone |
| `crew-update`, new step 6 | runs the report and, when the block is stale, asks once; `--apply` on "yes", and the commit is left to the user. The closing report names whether the block was refreshed |
| EXECUTION §9, `setup.md`, README | crew-update writes user config only on a yes: frozen knobs (0.40.5) and now the crew block |

Six new checks in `crew_test.sh`: a stale block is reported and the report writes
nothing; `--apply` leaves every byte around the block; the result reads current;
the kit's own block reads current; a file without markers and a file with two
blocks are never written.

### Added — "Upgrade a repo" in the README

One section: why updating the plugin does not update a repo, four steps
(plugin, `docs-upgrade`, `crew-update`, commit and check) with what each may ask,
and the one-off actions by the version a repo comes from. The menu links to it.
The same change fixes two menu links that never worked: GitHub keeps the
variation selector of `🛠️` and `🗺️` in the heading's anchor, so `#-for-maintainers`
and `#-roadmap` matched nothing; the two headings now use the plain emoji.

## [0.44.0] — 2026-09-27

In a docs-kit repo the brief is no longer a file of its own. It is the `## Brief`
section of the Backlog item, so it is committed and reaches every executor tree
through git, and `crew new` stops copying `briefs/` into trees.

### Changed — the brief lives in the ticket

`brief` had not changed since 0.26.0, and EXECUTION §10 listed its crew section as
deliberately absent. Crew moved on without it: the planner's templates took over
the hand-off, and one piece of work now left four copies of the same decisions —
the Issue, the Backlog item, a file in `briefs/`, and the scope lines of the chip's
prompt. Measured on the four repos running crew, 2026-09-27:

| Measure | Value |
|---|---|
| Backlog items, archived included | 62, of which 51 carry crew fields (planner-written) |
| items with a brief file behind them | 2 of 62, both direction work in one repo |
| brief files in the main trees | 13, 23.9 KB on average; 11 cite no document id |
| a Backlog item | median 2.4 KB, p75 4.0 KB |
| sessions that invoked `brief` | 29; the `Split` dialog was shown 0 times |
| executor trees holding a copy of `briefs/` | 8; the largest 78 MB, with a `node_modules` inside |

`crew new` copied `briefs/` only into a tree that had none, and trees persist since
0.31.0, so every tree kept the `briefs/` of the day it was built. One tree held two
files its main tree no longer had, and none of the main tree's current ones: a
planner prompt's `Brief : briefs/<file>.md` line pointed at a file the executor
either could not see or saw in an old version.

| Where | Now |
|---|---|
| `skills/brief` Phase 0 | detects `plain`, `docs-kit`, and crew (`scripts/crew role planner` succeeds). With crew it reads the planner's role file and restates none of it |
| `skills/brief` Phase 1.5 | with crew, the Backlog item is cut by the planner's rules: `scope_files`, `execution`, the split rule, `after_ref` on the later of two dependent items. Direction work (a survey, a roadmap) gets no ticket; it goes to the navigator as a report in `92_audit/reports/` |
| `skills/brief` Phase 2 | in a docs-kit repo the six sections become the ticket's `## Brief` — `### Phạm vi`, `### Ràng buộc`, `### Khi gặp`, `### Xong khi`; context and source of truth are cited by id, not written. With crew the hand-off is one chip per chain from the planner's templates |
| planner hat | every ticket it cuts carries the same `## Brief`. The three prompt templates lose the `Brief :` line and the three scope lines, and point at the ticket's section |
| executor hat, step 2 | reads the ticket's `## Brief`; an older ticket without one is read as before |
| `crew new` | copies nothing from `briefs/`. `own_files` still skips `briefs`, because trees built earlier keep their copy |
| `references/issue-capture.md`, EXECUTION §3 and §10, README | say where the brief lives; the §10 row is gone |

**Unchanged on purpose.** A repo without `docs/` gets the six-section file in
`briefs/` as before, split dialog and Workflow fan-out included; the owner chose
to keep that block for those repos. The full-lane "hand it over anyway" path also
still writes a file, because no Backlog item may exist before a Decision does, and
crew cannot run that work (`crew new` refuses a branch without a ticket).

**Upgrading.** Run `/docs-kit:crew-update` in each crew repo. Copies of `briefs/`
already sitting in executor trees are not removed by any command: they are
gitignored, they have no history, and a report an executor wrote there exists
nowhere else. Move what you need back to the main tree, then remove the rest by
hand — after the update, or the old `crew new` copies them in again.

## [0.43.0] — 2026-09-26

A planner can now wait for a ticket to land with a crew command, and learn from
it which tickets that landing lets start, instead of watching the dev branch with
a loop of its own.

### Added — `crew wait <nnn> [<nnn>…]`

Reported in GitHub issue #5, from a repo with a pool of six executors. A planner
ran five chains, three of them forking from one net ticket (an end-to-end tour of
every screen), and one final ticket after those three. The chains after the net
ticket got no chip until it merged, and the planner watched for that with a
hand-written loop in its own session:

```
until git fetch -q origin; git log origin/dev --grep='Closes: BACKLOG-369' | grep -q .; do sleep 60; done
```

| Where | Now |
|---|---|
| `crew wait <nnn> [<nnn>…]` | blocks until every ticket named has landed and no tree still holds its branch, then exits 0. It prints one opening line saying where each ticket is (`in e1`, `in main`, `not opened yet`, `landed`), one line per ticket as it lands with the sha that closed it, and then each ticket whose `after_ref` names one of them: `in e1, carried on by the chain's session`, or `ready: scripts/crew new 103`, or fast-pair in the main tree. Several numbers wait for all of them |
| `landed` | one function for "is this ticket on the dev branch": its closer there, or its doc reading done. `crew new` gated on the same two tests written inline; it now calls this, and `crew wait` exits on it, so the gate cannot mean two things |
| `crew new` refusing with `[new:after]` | adds `to be told when it lands: scripts/crew wait <predecessor>`, except when the session holding the predecessor carries the chain, since that session opens the ticket itself |
| EXECUTION §1, `tickets.md`, the crew README, planner hat | how to open the other tickets at a fork, and a ticket with more than one predecessor, with `crew wait` run in the background |

**It reads the local dev branch, not the remote.** Every crew session runs on one
machine, and `crew done` fast-forwards the main tree's dev branch before it
pushes, so a fetch loop only adds the push's latency. It polls every 30s, which
costs one `git log` and one read of `docs/23_backlog/`, and has no timeout, like
`crew lock acquire --wait`.

**It also waits for the tree to let go.** The closer reaches the dev branch at
step 5 of `crew done`, and the tree moves on to the chain's next ticket only
after the close-out and the push. Exiting at the closer would print that next
ticket as ready inside the window, and a chip opened for it then races the
session carrying the chain into it. So a landed ticket whose tree still holds
`work/b<nnn>` is waited on until `crew done` has handed the tree on or parked it.
A closer merged by hand into a tree nobody releases is waited on the same way,
and said so once. The test suite shows the window is real: with this check
removed, the wait on a real `crew done 101` exited early in three runs out of
three and printed `102  ready: scripts/crew new 102`, the ticket the chain's
session was about to take. That check depends on the timing of the poll, so a
second one holds the window open deterministically.

### Changed — a ticket with more than one predecessor carries no `after_ref`

Found while answering issue #5, which asks for `after:` as a list so a final
ticket can wait on three chains. `after_ref` holds one ticket, and pointing it at
one of the chains is worse than leaving it off: `crew new` gates on that chain
alone, and the session carrying it is handed the final ticket by its last
`crew done` while the other chains are still running. EXECUTION §1, `tickets.md`
and the planner hat now say to leave the field empty and open the ticket when
`crew wait <last of each chain>…` exits. A join in the field itself is left for a
design pass: which of three carrying sessions goes on into it, and where the
title's `first→last` walks back to, are both open.

### Tests

Fourteen checks on a fixture with two executors, known-bad first: a number with
no ticket and no number at all are refused. The blocking checks run a real wait
in the background with `CREW_WAIT_POLL=1`. One waits through a real `crew done`
of a chain ticket and expects both the carried successor and the fork's other
ticket to be named; one holds the handoff window open by merging a closer by hand
while the tree keeps its branch; one waits on two tickets that land apart; one
waits on a ticket nobody has opened yet. On 0.42.6's `crew`, all fourteen are red.
Six mutations each turn their own checks red: no held-tree check, exiting on the
first ticket instead of the last, no hint on `[new:after]`, the held line printed
on every poll, no successor block, and no landed test. The last one was invisible
at first: every waited ticket sat in a tree, so the held-tree check blocked on
its own, and the not-opened-yet check was added for it. Suite 244 → 258.

## [0.42.6] — 2026-09-26

A page rendered, an archive report printed or a feedback report filed from a
worktree now carries the project's name, not the name of the checkout it was
made in.

### Fixed — three scripts named the project after the folder they ran in

Reported in GitHub issue #5, from a repo with a pool of six executors: the planner
archived its own tickets in a clean worktree so the render would not pick up other
sessions' uncommitted docs, and every page came out titled after that worktree
until a junction named after the repo was put in front of it. The same holds for
any executor, whose tree is `<repo>-e<k>`: rendered on 0.42.4 from `myapp-e2`, the
pages read `myapp-e2 · docs`. Two more scripts took the name the same way.

| Where | Before, run from `myapp-e2` | Now |
|---|---|---|
| `docs_render.py`, every page's title and header | `myapp-e2` | `myapp` |
| `docs_archive.py`, the report's first line | `## docs-archive · myapp-e2 · preview` | `## docs-archive · myapp · preview` |
| `docs_feedback.sh`, the `repo:` field of a new report | `repo: "myapp-e2"` | `repo: "myapp"` |

The name is the main tree's folder, read as the first entry of
`git worktree list`, the resolution `crew` already makes for `REPO`. One function,
`project_name()` in `docs_render.py`, which `docs_archive.py` imports;
`docs_feedback.sh` is bash and repeats the rule, with a comment on each side
saying so. Only a root that is a worktree's top level is renamed. A docs root
below the top of a larger repo keeps its own folder name, and so does a worktree
of a bare repository, whose main entry is not named after the project. Everywhere
outside a linked worktree the output is byte-identical, and the samples change
only in the version they carry.

One new CI step builds `myapp` with a linked worktree `myapp-e2` and runs the
three scripts there, plus a docs root one level below a repo's top. Red on 0.42.4
with "a worktree render is titled after the checkout". Three mutations, each
restoring the old behaviour in one place or dropping the top-level guard, each
turn exactly their own assertion red.

## [0.42.5] — 2026-09-26

An executor now has one documented way to preview its own tree in the Browser
pane, and a `crew done` stopped by a preview config in the main tree says what
the file is and how to put it back.

### Fixed — previewing a pool tree dirtied the main tree or showed the wrong code

The desktop app's Browser pane reads `.claude/launch.json` only from the
session's root, which for an executor is the main tree, and nothing in the kit
said so. Measured on 2026-09-26 over 46 executor sessions in the four crew repos:
9 previewed a pool tree, and each improvised.

| What they did | Sessions | What happened |
|---|---|---|
| added a `cd ../<repo>-e<k> && …` config to the main tree's tracked `launch.json` and kept it while the server ran | 2 | the right tree, and a dirty main tree: one kept it dirty for over three hours, and another executor's `crew done` waited behind it for 1h33 |
| named a config from their own tree's `launch.json`, or the main tree's | 3 | the pane ran the main tree's server, no error: a name the main tree does not have starts another config from there |
| opened `file://` in their tree | 5 | failed every time, once with the file present |
| started a server from their tree and opened it by URL | 2 | worked |

Three behaviours were tried on the same day with the pane itself: a name found
only in a second folder's `launch.json` started the main tree's config; deleting
`launch.json` after `preview_start` left the server running, with `preview_logs`
and `preview_stop` still working; a server started from another folder and opened
by URL showed that folder, with the main tree untouched.

| Where | Now |
|---|---|
| `worktrees.md` | a section "Xem trước một cây executor": the three measured failures, the URL path in four steps (server from your tree on a port from the ticket number, wait for the port, `preview_start url`, stop it yourself), and for a named config, put `launch.json` back right after `preview_start` |
| executor hat, step 2 | two lines pointing there |
| `crew done` check 2 | still refuses, then adds `[done:preview]` when `.claude/launch.json` is among the files, with the `git checkout` that puts a tracked one back, or for a new one, remove it or keep it local through `.gitignore`. It asks git about that one path, since a new `.claude/` shows as `?? .claude/` in check 2's list |
| EXECUTION §6 | says so, and why the file is not exempted |

Considered and dropped: exempting `.claude/launch.json` from check 2. It would
have unblocked 1 of the 11 real check-2 refusals in the four repos and none of the
wrong-tree previews, it would be the first file check 2 does not count, and a
ticket whose own merge touched the file would fail the fast-forward and be
reported as "dev kept moving".

Four checks. On 0.42.4 the two hint checks are red; exempting the file turns
three red, a hint on any dirty file turns the "other file" check red, and reading
the name off check 2's list turns the untracked check red. Suite 240 → 244. The
fix reaches a repo through `/docs-kit:crew-update`. A repo whose own memory
teaches the old recipe (put `launch.json` back after `preview_stop`) keeps
following it until that memory changes.

## [0.42.4] — 2026-09-26

`crew done` now prints a few lines for the repo's typecheck and tests instead of
their whole output, and its close-out commit carries the regenerated
`docs/INDEX.md` and `docs/MAP.tsv`, so the index agents read no longer calls a
landed ticket open.

### Fixed — the close-out left the index behind

Measured on 2026-09-26 from real executor sessions in four repos. `crew done` ran
`docs_close --apply`, committed the ticket's status and audit line, and printed
"Re-run docs_render.sh — docs/INDEX.md and docs/MAP.tsv are now stale". Of the 50
sessions that saw that line, 8 ended without a render, all of them executors, so
the index kept reading `open` for a ticket already on the dev branch. One executor
spent five tool calls working out whether a render in the shared main tree was its
job, and a render there was no answer anyway: four of the five repos track both
files, so it left changes that check 2 refuses the next `crew done` on. One repo
has 14 hand-made "đóng sổ" commits doing this step by hand.

| Where | Now |
|---|---|
| `docs_close.py --apply --refresh` | after writing anything, rewrites whichever of `docs/INDEX.md` and `docs/MAP.tsv` exists, through the renderer's own builders (`refresh_text_models`). It never creates either, and never touches the HTML pages, which embed a stamp and a git ref and would churn on every close-out. The bare `--apply` is unchanged |
| `crew done` close-out | runs `--apply --refresh`, and the commit's bound grows from the Backlog doc and `LOG.md` to include `INDEX.md` and `MAP.tsv`, still limited to the paths that became dirty while docs_close ran |
| `docs_render.py` | `text_models()` is the one list of the two text models, and the full render writes from it; the samples are byte-identical apart from the version |
| STANDARD §6.1 and §10, EXECUTION §4 and §6, `worktrees.md` | say so; `worktrees.md` also tells an executor that nobody renders in the main tree after `crew done` |

**Why `--refresh` is opt-in.** `scripts/crew` is stamped into each repo, while
`docs_close` runs from the plugin, and the two drift apart: one of the four crew
repos still runs a `crew` older than 0.39.0. A `crew` stamped before 0.42.4 runs
the bare `--apply` and commits only the Backlog doc and `LOG.md`, so a refresh by
default would leave it a dirty `INDEX.md` that check 2 refuses the next merge on,
which is the failure 0.41.1 removed. Opt-in keeps both mixes safe. An old `crew`
with this `docs_close` behaves exactly as before, which the CI step asserts on the
bare `--apply`. This `crew` with an older `docs_close` has the flag ignored, as
every unknown flag is. Both mixes were run on the crew fixture and left the main
tree clean. The fix takes effect in a repo once both halves are current: update
the plugin, then run `/docs-kit:crew-update`.

### Fixed — the gates streamed the repo's whole output

One green `crew done` in agentic-ai printed 10,539 characters of passing tests
into the executor's context. In the two measured runs that failed, the line that
decided them (`check 2`) sat under all of that. Executors had learned to cut it
themselves: **30 of 45 `crew done` calls, in 15 of 23 sessions, were piped
through `tail` or `grep`**, as short as `tail -5` or `grep -E "crew:|CLOSE"`,
filters that also drop crew's own lines, such as the file list under
`[done:closeout]`.

| Where | Now |
|---|---|
| typecheck and tests in `crew done` | the output goes to `../<repo>-crew/logs/b<nnn>-typecheck.log` and `…-test.log`. The command prints the path, then on a pass the last 8 non-blank lines (where node, jest, vitest and pytest print their counts), and on a failure the last 40 on stderr before the same `typecheck failed in` / `tests failed in` line, now naming the log |
| `setup_cmd` | logged the same way as `setup-<executor>.log`, one line on a pass |
| executor hat, `worktrees.md` | the report's test counts come from those summary lines; do not filter `crew done` |

Stated ceilings: a runner that prints its counts before a long tail of other
output will not show them in the last 8 lines, though the log has everything. An
executor branch that commits a rendered `INDEX.md` of its own now meets a merge
conflict on that generated file at step 1 of the next `crew done`; none of the
ticket commits in the four repos did.

Considered and dropped from the same audit: printing the session title from
`crew new` and `crew done`. The six stale-title warnings it was meant to answer
all came from one repo whose stamped `scripts/crew` predates 0.39.0 and so never
computes `finished`; `crew-update` fixes that, not a new output.

Six checks, five of them red on 0.42.3; the sixth ("nothing is left in the main
tree") goes red when the close-out bound leaves `INDEX.md` out. Three mutations of
the crew code and two of docs_close (creating a missing model, refreshing without
the flag) each turn a check red. Suite 234 → 240. One new CI step, red on 0.42.3 with "docs/INDEX.md is stale".

## [0.42.3] — 2026-09-25

An explanation now closes with one to three check questions, one per core
change, asked with AskUserQuestion. They lead the reader to the answer instead
of testing them, and the explanation file carries each answer, folded under a
click, saying where a reader goes wrong and why.

### Changed — the check questions guide instead of testing

Two rules from the owner on 2026-09-25. First: the check question is asked with
AskUserQuestion, helps the reader pick the right answer and understand the
problem instead of setting a puzzle ("if you do not know, re-read section A in
the page"), and the page holds the answer, shown only when clicked. In the
session that asked, two check questions typed at the end of the chat were both
left unanswered. Second, after one question left two of an explanation's three
main changes unchecked: ask one to three questions, each about one change to the
workflow or the code, the most important first, and make every answer say where
a reader goes wrong and why.

| Where | Now |
|---|---|
| `skills/explain/SKILL.md`, step 3 | one to three questions, one per core change, most important first, never a fourth, all in one AskUserQuestion call. Options are real readings of the model (the right one and one or two misreadings the drawing could produce) plus "Not sure", whose description names the section to re-read; nothing is marked recommended and the right answer is not always first. Every answer names, per wrong option, the reading behind it, why it is tempting and the fact that rules it out. Gate 2 closes only when every question is answered right |
| `skills/explain/template.html` | ends with one check card per question: the question word for word, where to look, and inside `<details>` the answer, its section, and a "where a reader goes wrong" list |
| `gates.md` gate 2, EXECUTION §8, README, the crew snippet | the same rule; the snippet says "1–3 câu kiểm" in the bytes "một câu kiểm" took, still 2390 of 2400 |
| explain-gate hook | unchanged: an HTML file sent to render earlier in the same turn already opens the gate for the AskUserQuestion that follows (0.40.4) |

Stated ceiling: the page cannot tell whether the reader opened an answer before
choosing, so a right answer after a look reads the same as one without. The
questions still find what the drawing failed to carry, which is what they are
for.

Four checks, each red on 0.42.2 or on this entry's first draft (the template had
no check card; step 3 asked one question and named no misreadings); five
mutations (no fold, the answer beside the question, step 3 without the tool,
step 3 without the one-to-three rule, an answer with no misreading list) each
turn at least one red. Suite 230 → 234.

## [0.42.2] — 2026-09-24

An executor that commits its ticket straight onto the dev branch in the main tree
is now seen: by the board the moment it happens, and by `crew done` when the
ticket lands.

### Fixed — a closer that skipped its branch went unnoticed

Measured twice on 2026-09-24 with a real executor session (Haiku): it ran
`crew new 332` and got e1 on `work/b332`, then committed the ticket's work,
trailer and all, straight onto main in the main tree, redid it in e1 and ran
`crew done 332`. Check 2 sees only uncommitted files, so nothing warned;
`log.tsv` got `SIZE declared=1 actual=0`; and from the second the stray commit
landed, the board and the title read e1 as `finishing` while e1 had no commit at
all. Reproduced in a fixture, which also showed the audit line citing the stray
commit's sha.

| Where | Now |
|---|---|
| the signature | a commit carrying `Closes: BACKLOG-<nnn>` that is not on `work/b<nnn>`'s first-parent line. A range test (`work/b<nnn>..<dev>`) reads clean again after a `crew done` that merged the dev branch in and then died on a red test; the first-parent line does not. The id is matched whole, so BACKLOG-1000's closer is not BACKLOG-100's |
| `crew status`, `crew name` | the executor row ends `bypass=<sha>`, and the stray commit no longer moves the tree to `finishing`: that state now needs a closer the branch made itself |
| `crew done` | still lands and closes out (the commit is already on the shared dev branch, so refusing would undo nothing), then prints `[done:bypass]` with the sha and logs a `BYPASS` line |
| the carried summary (0.41.2) | the ticket's row ends `bypass=<sha>`, so a chain's final report carries it |
| executor hat, `worktrees.md` | a ticket's commits belong in its executor tree; on `[done:bypass]`, report the sha rather than rewrite the dev branch |

Stated ceiling: a stray commit **without** the trailer looks like any other
commit on the dev branch, and nothing here can tell whose it was. Considered and
not built, by the owner's choice: a PreToolUse warning at `git commit` time (the
only place that could see it before it happens, but it reads command text, so
`git commit -F <file>` slips past), and a refusing `crew done` (it would need an
override flag, one more option for an agent to get wrong).

Suite 222 → 230 checks; eight mutations of the new code each turn at least one
check red.

## [0.42.1] — 2026-09-24

The chain code in `scripts/crew` crashed under gawk, so 0.42.0 went red on GitHub
while every local run of the same suite was green.

### Fixed — `crew status` and `crew done` where awk is gawk 5.2.1

`CHAIN_AWK` (0.41.0) handed array elements straight to its own functions, for
example `sorted(succ[k], kids)`. For the last ticket of a chain, `succ[k]` has only
ever been read, and gawk 5.2.1 — the awk on GitHub's `ubuntu-latest` — dies on
that with `fatal: internal error: … unexpected parameter type Node_illegal`. The
board's `chains:` block and the chain line of `crew done` printed that error in
place of their rows: six checks red on GitHub, 216 of 222 passing. The local runs
use BSD awk, which accepts the call. All five such calls now pass a copy
(`succ[k] ""`), and a comment above `CHAIN_AWK` says why.

`v0.42.0` stays where it is. Take 0.42.1 on any machine whose awk is gawk.

## [0.42.0] — 2026-09-24

From a ticket number you can now tell which planner to go back to: every title
reads project → role → task, the task names the document the work serves, and a
planner working one subject wears that same document in its title.

### Changed — one title grammar, `<repo> · <role> [· <task>]`

Measured 2026-09-24 on four repos: with several planners open, every one was
titled `<repo> · crew/planner`, and from `b<nnn>` alone the user could not say
which planner to return to. The user set the order (project, then role, then
task) and dropped the `crew/` prefix to win the width back.

| Session | Before | Now |
|---|---|---|
| executor in the pool | `myapp · e1 · b157 · processing · crew/executor` | `myapp · executor · b157 · d009 · e1 · processing` |
| executor on a chain | `myapp · e1 · b334 · 332→336 · processing · crew/executor` | `myapp · executor · b334 · d009 · 332→336 · e1 · processing` |
| fast-pair executor | `myapp · main · b010 · processing · crew/executor` | `myapp · executor · b010 · i020 · main · processing` |
| hat on a ticket | `myapp · b157 · crew/tester` | `myapp · tester · b157` |
| subject planner | none | `myapp · planner · d009 co-vi-the-theo-von-hien-tai` |
| any other hat | `myapp · crew/steward` | `myapp · steward` |

The ticket leads the task part, because a list that cuts a long title keeps its
head. The executor grammar lives in one function, `exec_title`, which `crew name`
compares against and `crew new` prints; before, `crew new` spelled it out twice.

### Added — the subject, read from `source_ref`

A ticket's **subject** is the document its `source_ref` names, shown as a token:
`d009` for DECISION-009, `i020` for ISSUE-020. The link was already in every
ticket and already resolved by the validator; nothing showed it. A ticket with no
readable `source_ref` keeps the rest of its title.

| Where | Now |
|---|---|
| `crew name planner <subject>` | titles a subject planner `<repo> · planner · d009 <slug>`, the words read from the document's file name. Takes `d009`, `D9` or `DECISION-009`; refuses an id with no document (`[name:subject]`) |
| `crew name <hat> <nnn>` | `<repo> · <hat> · b<nnn>` |
| `crew name executor <subject>` | refused: an executor's subject is its ticket's `source_ref` |
| `crew name … --group` | prints the desktop sidebar groups the session belongs in, best first: `<repo> · d009 <slug>`, then `<repo>` |
| planner hat | a **subject planner** section: open one only for a subject that will produce more than one ticket (3 of 49 source documents did, across four repos); how to open it; its group; retitling when the Issue becomes a Decision; closing its group when the subject is done; the id race between planners cutting tickets at once |
| executor, steward, navigator, tester, devops hats | the new title, and one line: join the sidebar group `--group` prints |
| `roles.md` | the grammar table, and a **sidebar groups** procedure every hat follows |

Three other keys were dropped, with the reasons in EXECUTION §3: a number per
planner, the kind of work (`techdebt`, `hotfix`, `ft/<name>` — the user's own
first scheme), and the app's `spawnedFrom` link. That link is present on 40 of 40
chip-born executors, but it names the session that made the chip, so with a
coordinating planner every executor would point at the coordinator.

### Added — sidebar groups, desktop only, opt-in by the user's own sidebar

Measured on the user's sidebar on 2026-09-24: moving one session into a group
switched the whole sidebar out of its project view, every other session fell
into one bucket, and the user read it as the rest being gone. So a session joins
a group only when that group already exists, the kit never creates a project
group, and only a subject planner creates a group — its own — and only when the
project's group already exists. Groups sit in creation order and nothing
reorders them, so a subject group lands at the bottom until the user drags it.

### Changed — title-nag reads the new grammar and carries the old one over

With no `crew/` marker, a title's second field is a crew role only when `crew
role` finds a stamped role file for it, so `myapp · notes · …` is left alone. A
title in the pre-0.42 grammar is still a crew title by its marker; it gets one
nag that says `this session's title is in the grammar before 0.42.0` and the
title to move to.

Upgrading: every open crew session is nagged once at its next stop. The always-
loaded crew snippet is at 2390 of its 2400 bytes.

Suite 208 → 222 checks. Run against 0.41.2's script and hook, 12 of the 14 new
checks are red; the other two assert silence, and both turn red when the hook's
role-file gate is removed.

### Shipped with it — 0.40.0 through 0.41.2

Those nine versions were built on parallel branches and never pushed one by one;
they reach `main` in this push, stacked in version order. 0.40.4 and 0.40.5 now
sit under 0.41.0, so the check counts in the 0.41.x entries below are those of
the stacked history (11 higher than on their own branches). Only `v0.42.0` is
tagged.


## [0.41.2] — 2026-09-24

A chain is carried by a session that was given it, not by any session that
happens to open its first ticket, and that session's final report says where
the chain stands.

### Fixed — a one-ticket session left its tree on a branch nobody worked

Measured with three real executor sessions on one `332→333→334` chain, on
0.41.0: the two given the planner's chain prompt carried it end to end, but the
one given the ordinary one-ticket prompt for 332 stopped after `crew done 332`,
rightly, since its prompt put 333 out of scope. `crew done` had already switched
e1 to `work/b333` because of the `after_ref` line, so the tree sat on a branch
with nobody working it, and the board read `e1 on 333 · processing`, word for
word what a live session looks like. The order of a chain is a fact about the
tickets, while who carries it is a fact about a session, so the second one is
now said once, by the session, at its first `crew new`.

| Where | Now |
|---|---|
| `crew new <nnn> --chain` | this session carries the chain from `<nnn>` on; logged on the ticket's `NEW` line in `../<repo>-crew/log.tsv`, and each handoff's own `NEW` line carries it on, so the flag is given once. Without it, `crew new` says the session takes the ticket alone and `crew done` will park |
| `crew done <nnn>` | hands the tree on only for a session carrying the chain; otherwise parks, tagged `[done:alone]`, and prints `scripts/crew new <next> --chain` for whoever carries on. Each handoff prints the chain's progress line in the board's words |
| the carrying session's last `crew done` | prints `carried  :` and one row per ticket it carried, oldest first: the sha that closed it on the dev branch, `declared=`/`actual=`, doc status, and `not carried yet:` with the command for what is left |
| `crew new` refusing a chained ticket | says whether the session holding its predecessor carries the chain, instead of promising that it will open this one |
| `crew status` | a holder not carrying the chain reads `e1 on 101 (this ticket only)`; the arrow for a chain nobody carries ends `--chain` while more than one ticket is left; a fork line says "a session carrying the chain goes on from … into …" |
| planner's chain prompt | first command is `scripts/crew new <first> --chain`, and it asks for one final report for the whole chain |
| executor hat | step 1 runs `--chain` only when the prompt says so; mid-chain it writes one progress line instead of a full report; `[done:alone]` means stop, unless the prompt gave the whole chain; a **chain report template**: section 0 is a per-ticket table built from the `carried` block, followed by one sentence saying whether the tree was freed or where the chain stopped and what command the next ticket needs, then the usual five sections |

Upgrading mid-chain: a chain session opened on 0.41.0 has no `chain` mark on its
`NEW` lines, so its next `crew done` parks with `[done:alone]` and prints the
`crew new <next> --chain` that resumes it, from the same tree.

Suite 194 → 208 checks. Ten mutations of the new code, each run against the full
suite, turn at least one check red.

### Fixed — the crew suite could commit into the kit checkout

`crew_test.sh` ran from wherever it was started, normally the kit checkout. The
close-out helper `cowork` finds the tree holding a work branch and runs
`cd "$tree" && git add -A && git commit`; during a mutation run no tree held
`work/b102`, the path came out empty, `cd ""` succeeded without moving, and the
commit swept the change in progress into two stray commits on the kit's own
branch. The suite now `cd`s into its scratch directory first, and `cowork`
refuses an empty path.

## [0.41.1] — 2026-09-24

`crew done` closed a ticket out and then left the close-out lying in the main
tree, where it stopped the next `crew done` and never reached the remote.

### Fixed — the next `crew done` died on the last one's close-out

`crew done` ran `docs_close --apply` on the main tree, which flips the Backlog
doc to `status: done` and appends the audit line, and committed neither. The next
`crew done` for any ticket then died at check 2, naming exactly those two files,
and its hint guessed "an open fast-pair edit?". Reproduced on 0.40.3 with two
tickets back to back. Two parallel executors met it already; a chain session
(0.41.0) met it on every ticket after the first, and 0.41.0 shipped that as a
stated ceiling. The push also ran BEFORE the close-out. Measured on 0.41.0 with
three tickets, each close-out committed by hand: ticket N's `status: done` reached
the remote only with ticket N+1's push, and the last ticket's never left the
machine (remote held 001 and 002, not 003).

| Where | Now |
|---|---|
| `crew done`, step 6 | commits exactly what `docs_close` wrote, as `docs: close-out BACKLOG-<nnn>` on the dev branch, with no `Closes:` trailer of its own; then pushes, so the remote gets the merge and the close-out together |
| what counts as "what it wrote" | the paths that became dirty while `docs_close` ran, bounded to a Backlog doc and `92_audit/LOG.md` — the only files `docs_close --apply` can write. An edit another session starts meanwhile stays out, and stays put |
| a file already dirty when the close-out starts | left out of the commit and named, tagged `[done:closeout]`: it holds someone else's edit |
| a commit the repo's pre-commit hook refuses | reported with `[done:closeout]` and the files; never bypassed, and the merge that already landed does not fail |
| check 2's message | names the other cause: "an open fast-pair edit, or a close-out nobody committed ([done:closeout])?" |
| EXECUTION §1 · §5 · §6, `tickets.md`, `worktrees.md`, `executor.md`, the `pair_state` comment | the 0.41.0 ceiling is gone; §5's asymmetry keeps its rule and changes its reason: the main tree is still shared, and `/docs-kit:docs-sync` still leaves a fast-pair ticket's close-out uncommitted there |

With `docs_close` unreachable (a plain terminal, ISSUE-014) nothing is written,
so nothing is committed — never an empty close-out commit.

### Tests

Eleven checks on a fixture with a bare remote, the known-bad shape first: the second
`crew done` in a row, red on 0.41.0 with check 2's two files. The race is made
deterministic twice: a `docs_close` wrapper that edits `README.md` while it runs,
and a `post-merge` hook that edits `LOG.md` between check 2 and the close-out —
git runs it on the main tree's `--ff-only` merge, which is exactly that window.
A refusing `pre-commit` hook covers the reported-not-bypassed path, and a chain
of two runs end to end with no hand commit. Five mutations each turn exactly their
own check red — push before the close-out, no write-scope bound, no before/after
difference, a silent refusal, a trailer on the close-out commit — and removing
the commit altogether turns the nine that depend on it red. The eleventh came
from explaining this mechanism before shipping it: an audit-only close-out (the
executor had flipped the status inside its own ticket) was titled
`docs: close-out BACKLOG-docs/92_audit/LOG.md`, because `set --` had reused the
positional parameters and `$1` was a path by then; every close-out body named the
wrong `crew done` for the same reason. It was red before the fix.
`scripts/crew_test.sh` is at **194 checks**.

## [0.41.0] — 2026-09-24

A run of dependent tickets can now be written down as a chain, and one executor
session carries the whole chain without its tree ever becoming free in between.

### Added — chains of dependent tickets (GitHub issue #4)

Reported from a repo with about 330 Backlog items and a pool of 6 executors. A
run of 8 tickets each moved a route file into a folder tree the one before it
created, so ticket N+1 edited the mount file ticket N built and none could run
side by side. One session per ticket meant 8 hand-offs, each a session the owner
starts by hand plus a re-read of the context. The owner split the run into two
lanes of 5 and 3 and asked one executor to carry each, and then nothing said so:
the title and `crew status` each named one ticket, the order of the chain lived
only in a chat message between two sessions, and a hand-typed `b332-336` title
went red on every later ticket because `crew name` computes one number.

The planner records the order on the later ticket as `after_ref: BACKLOG-<nnn>`.
It is a `*_ref`, so the validator's ref check already resolves it. The rule in
EXECUTION §1 becomes **one ticket = one branch; one session per chain**, and a
ticket nobody chained is a chain of one.

| Where | Now |
|---|---|
| `crew new <nnn>` | refuses with `[new:after]` until the predecessor has landed on the dev branch (its closer on dev, or its doc `done`), and names the executor carrying it when it is in flight; an `after_ref` naming anything but a Backlog item is refused with the reason. It also takes the free executor the session is standing in before any other |
| `crew done <nnn> [--park]` | when a ticket names this one in `after_ref`, the tree goes straight from `work/b<this>` to `work/b<next>`, cut from the dev branch that now holds this merge, under the `assign.lock` mutex `crew new` claims with. `--park` ends the chain session instead. At a fork it continues into the lowest-numbered successor and names the rest; a `fast-pair` successor runs in main, so the tree is parked |
| `crew name executor` | `<first>→<last> ·` after the ticket: `myapp · e1 · b334 · 332→336 · processing · crew/executor`. A ticket in no chain keeps exactly the title it had, so the title-nag hook needs no change |
| `crew status` | a `chains:` block — landed, carried by whom, queued — with an arrow when no session carries a chain that has a ticket ready, a line per fork, and a note for an `after_ref` loop. Absent when no chain has an open ticket |
| EXECUTION §1 · §6 · §10, `tickets.md`, `roles.md`, `worktrees.md`, the crew README, `planner.md` (field + a chain prompt), `executor.md` (the loop through a chain), `crew-init` step 6 | the rule and how each hat uses it |
| crew snippet | "Một phiếu – một nhánh; một phiên mang một chuỗi `after_ref`" — 2397 of its 2400 bytes |

**The chain's executor stays busy through every `crew done`.** A parked tree is
a free tree, since `exec_free` asks only "detached and clean", and a free tree is
what the next `crew new` takes. Parking after each ticket and letting the session
run `crew new` for the next would open exactly the window in which another
session takes the tree the chain session is sitting in. So the switch happens
inside `crew done`, and the pin stays the checked-out branch, with no reservation
file.

Two ceilings, stated. `docs_close` leaves the close-out it writes uncommitted in
the main tree, so the next `crew done` in a chain meets check 2 until someone
commits those two files, exactly as two parallel executors already do. And a
leftover file that keeps the tree on the old branch also stops the handoff; after
clearing it the session runs `crew new <next>` from inside that tree.

### Tests

26 checks on a fixture that walks a three-ticket chain through the real
`crew done`, the known-bad shape first (`crew new` for a ticket whose
predecessor has not landed). The busy property is checked three ways: the tree
holds the next branch, the board row reads it busy, and the executor's own
reflog shows the move `work/b101 → work/b102` with nothing in between, because
park-then-switch ends in the same state and only the move differs. Seven
mutations each turn their own checks red: no handoff, park-then-switch (exactly
one check, the reflog one), no gate, no cwd preference, no title segment, no
board block, and no loop guard on the title (exactly one check). The chain's two
awk programs print byte-identical output under BSD awk and mawk.
`scripts/crew_test.sh` is at **183 checks**.

## [0.40.5] — 2026-09-24

Every reader of `.docs-kit.json` falls back to the kit's default only when a key
is absent, and crew-init had been writing the defaults in. A knob copied at its
default outranks every later change to that default, so a kit release could not
retune the repos that needed it most.

### Fixed — crew-init froze the tuning knobs at the version it ran

Found while shipping 0.40.4, which could not change `draw_tools`' default for the
repos that carried it. Measured on the four crew repos of one machine, with
equality read the way each reader reads a value (`copy: []` is not the default,
since an absent `copy` means `["node_modules"]`):

| Keys | Written | Equal to the fallback | Tuned |
|---|---|---|---|
| knobs crew-init never asks about: `reader_cap`, `wait_budget_min`, `draw_tools` | 9, in 3 repos | 9 | 0 |
| `enforce` | 4 | 4 | 0 |
| the nine asked fields | 36 | 14 | answers |

The cause is one line in crew-init, "Fields and defaults: EXECUTION §9", pointing
at a block that called itself "every field has the default shown" while 5 of its
13 values were samples. The same line produced no knobs in the repo stamped on
2026-09-01 and all three in the three stamped from 2026-09-13 on.

An asked answer that equals its fallback is kept. `dev_branch: "main"` in a repo
whose dev branch is main is a fact about the repo, and agentic-ai's
`main`/`production` pair names two branches that exist. Dropping them would let
a future default move them.

| Where | Now |
|---|---|
| `crew-init` step 3 | writes the nine asked fields and `enforce: false`, never a knob |
| `scripts/crew_knobs.py`, new | reports each knob present at exactly the current default as `[knob:frozen]`; `--drop` removes exactly those and rewrites the file in the 2-space JSON form all four configs already use, so the diff is the dropped lines |
| `crew-update`, new step 5 | runs the report and, when it names a knob, asks once; drops on "yes" and leaves the commit to the user |
| EXECUTION §9, `setup.md` | the sample block loses its knobs, and a table gives every key's fallback and whether crew-init asks it |

`enforce` stays written. STANDARD §8 fixes its default at `false`, so a written
`false` cannot block a release, and `setup.md` tells people to flip it in place.
`crew-update` no longer promises "no config writes": its description now says
"no unasked config writes" (8 bytes; the skill descriptions total 3493 / 3500
with 0.40.0 counted).

### Tests

Six checks, the known-bad shape first: the three-repo config reports its three
knobs and none of its asked answers or `enforce`; a tuned value and a crew-off
repo stay quiet; `--drop` removes exactly the reported keys; and the script's
table matches the fallbacks read out of `scripts/crew` and the hook's
`DEFAULT_DRAW`, so dropping stays a no-op on the day. Seven mutations (never
frozen, an asked field treated as a knob, `draw_tools` always frozen, `--drop`
taking `enforce`, a drifted table, JSON equality instead of the reader's, crew-off
read as none) each turn their own checks red. `scripts/crew_test.sh` is at
**157 checks**.

## [0.40.4] — 2026-09-24

`explain` listed three surfaces to draw on and never said which one the reader
gets. In the desktop app's Code tab the reader asked for a fourth by name, and
the explain-gate warned on it.

### Changed — the explanation is a file where the host can show one (FEEDBACK-015, issue #3)

Reported from a crew repo. Across three sessions in the Code tab, one widget
drawing returned "rendered and shown" and the user answered that they saw no
picture; two ASCII drawings were brushed aside; three standalone HTML files sent
with `SendUserFile` `display: "render"` were each read, and the check question
after the first was answered right on the first try. The user asked for that
form by name: short, coloured, and kept apart from the chat.

The report's premise, that only the file reaches the user in that tab, was
measured before anything was edited, and it does not hold. Every transcript on
this machine comes from the desktop app, and they hold 68 widget calls: none drew
a report of a missing picture, and several drew replies about what the picture
showed. So the file comes first because readers prefer it, and the widget stays
second rather than being retired.

| Where | Now |
|---|---|
| `skills/explain/SKILL.md`, new section "Where the picture goes" | a session that has `SendUserFile` puts the whole explanation in one HTML file and keeps 2–4 lines plus the check question in the chat; otherwise the widget, an Artifact or a mermaid block as before. Ids go in both places, since a scratchpad file cannot resolve a repo path; the fast-lane marker stays in the chat, since the hook reads only the chat; and the reader's "no picture" outranks the tool result |
| `skills/explain/template.html`, new | the reported file's shape: numbered cards headed by the reader's question, one SVG each for the skill's three shapes, a one-sentence strip under each, option cards and a table with numbers last; colour tokens on `:root` with a dark set, every placeholder in `[brackets]` |
| explain-gate | a `SendUserFile` counts as a drawing when a path ends in `.html`, `.htm`, `.svg` or an image extension and `display` is not `"attach"` |
| `gates.md`, EXECUTION §8 · §9 | the new evidence, and the hole it does not close |

The file evidence does not go through `crew.draw_tools`. crew-init writes the
default list into `.docs-kit.json` verbatim, and 3 of the 4 crew repos on this
machine carry it, so adding a default entry would have reached one repo. A name
match alone was also wrong: it would open the gate on a changelog sent as an
attachment.

Not closed, and now stated in EXECUTION §8: the gate cannot see whether the
reader saw the picture. The widget case above opened it by its own rule, and
only the skill's "believe the reader" rule answers that case.

### Tests

Five checks, known-bad first: a picture sent as an attachment and a text file
sent to render stay red; an HTML file sent to render, a picture with no
`display` set, and a repo whose config carries the verbatim default list all
open the gate. Six mutations (no attach test, any extension, the naive
`draw_tools` route, an omitted display read as attach, a case-sensitive
extension, no file clause) each turn their own checks red; the `draw_tools`
route turns three. `scripts/crew_test.sh` is at **151 checks**.

## [0.40.3] — 2026-09-19

`crew-init` settled where work lands, then left the one ref every tool outside
crew reads pointing somewhere else. Between two releases, every session in a crew
repo diffed against the prod branch.

### Fixed — `origin/HEAD` stayed on the prod branch (FEEDBACK-007)

Reported from a repo with `dev_branch: dev`, `prod_branch: master`, and `master`
as the GitHub default. A clone points `refs/remotes/origin/HEAD` at the GitHub
default, and nothing in crew looked at it again. Measured there: Claude Code's
diff pane in "all" mode showed 30 commits and 78 files, every unreleased change
since `master` last moved on 2026-09-01, and the session context read
`Main branch (you will usually use this for PRs): master`.

The report left one risk unmeasured: whether that "Main branch" line comes from
`origin/HEAD`. Read out of CLI 2.1.275, it does. The default-branch reader takes
`refs/remotes/origin/HEAD` from the git dir every worktree shares, and when the
ref is unset it tries `origin/main`, then `origin/master`; the diff pane's
`defaultBranchIfKnown` reads the same ref. So an agent following that hint opens
its PR against the branch that takes no direct commit, and an unset ref is no
safer while `origin/master` exists.

| Where | Now |
|---|---|
| `crew status`, `main tree:` block | a `default` row when `origin/HEAD` names another branch or is unset, carrying the fix: `git remote set-head origin <dev>`, or "push first" when `origin/<dev>` does not exist, because `set-head` refuses that. Silent with no `origin`, and left to the bottom note when `dev_branch` itself does not exist |
| `crew-init`, new step 3.5 | offers the command once `dev_branch` is written, with its three limits inside the question: one run covers every worktree, it is local to the machine, and it does not move `gh pr create`, which reads the GitHub default |
| `crew-init`, step 1.5 | `origin/HEAD` no longer ranks as a dev suggestion; it ranks for prod, after the named branches |
| `crew-update`, step 4 | runs `crew status` and asks the same question when the row is there, which is how repos already on crew get the fix |
| `crew-status` | reads the row back and leaves the fix to the user |
| `setup.md`, EXECUTION §9 · §10 · §11 | what reads the ref, what resets it, and changing the GitHub default as the owner's alternative |

The board names the command and never runs it, and no key silences the row:
repointing a ref every tool reads is the user's call, and someone who keeps it on
prod on purpose pays one line on the board.

Not measured here: git 2.48 added `remote.origin.followRemoteHEAD`, and with
`always` every fetch resets the ref. This machine runs git 2.39.5, so `setup.md`
states it as documented behaviour.

### Tests

Six checks on the row, the known-bad shape first (the reported one: `origin/HEAD`
on `master`), then unset, unpushed dev, the quiet form, no `origin`, and a ghost
`dev_branch`. Five mutations to the new code (no `origin` gate, no local-branch
gate, no mismatch test, no push-first, unset reported as fine) each turn exactly
their own check red. `scripts/crew_test.sh` is at **146 checks**.

## [0.40.2] — 2026-09-19

The rule that an example id is written `NNN` had outlived its reason. It now
states the reason it still has, and the kit stops breaking it in the places where
breaking it costs the most.

### Changed — the `NNN` rule, argued from what still reads ids

`references/issue-capture.md` justified `ISSUE-NNN` / `DECISION-NNN` /
`BACKLOG-NNN` by the Stop hook's engagement check, which read ids out of the
transcript. That check went in 0.25.0, and no hook has read an id out of
transcript text since. The rule survives on another reason, measured before
anything was edited:

- **Examples get pasted.** Of the 11 layer-1 documents added beside a scaffolded
  one in five real repos, 10 carry the template's instruction note verbatim,
  `DECISION-NNN` included.
- **The numbers examples reach for are taken.** `DECISION-000` exists in 5 of those
  repos, `ISSUE-001` and `BACKLOG-001` in 4, and no tool that acts on an id can
  tell a pasted example from a real reference.

Each place an id is consumed, reproduced on a scratch repo:

| Pasted into | With digits | With `NNN` |
|---|---|---|
| a `Closes:` trailer | a commit for BACKLOG-013 carrying the digest's own example, `Closes: BACKLOG-012`, closed 012 and printed `CLOSE BACKLOG-012 — status -> done, audit line` | nothing to do; 013 visibly stays in progress |
| `source_ref:`, an `amended_by` entry | `DECISION-000` resolves, and the validator prints nothing | `NOTE [ref]`, `NOTE [amended-by]` |
| the ref column of an audit line | a pasted `BACKLOG-012 (DECISION-003)` made the real close-out of 012 write no audit line | records nothing |

None of the 33 real `Closes:` trailers in those repos came from an example: the
four that reuse an example's number (`001` twice, `012` twice) each match their
own Backlog document. So
the section now calls the rule what it is, insurance against a silent failure,
and scopes it to examples shaped like something a tool reads. Prose that cites a
real item keeps its digits.

### Fixed — the kit broke the rule where agents copy from

Every example below was in trailer, frontmatter or audit shape and carried
digits; each now reads `NNN`:

| Where | Was |
|---|---|
| `templates/docs/README.md` — the digest scaffolded into every repo | `Closes: BACKLOG-012` |
| STANDARD §4, all four frontmatter blocks | `id:` and `*_ref:` values ending in `-001` |
| STANDARD §4, the audit-line example | `BACKLOG-012 (DECISION-003)` |
| STANDARD §6.1, the commit example | `Closes: BACKLOG-012` |
| EXECUTION §6 and `templates/crew/docs/worktrees.md` | `Closes: BACKLOG-157` |
| `templates/docs/02_architecture/architecture.md` | a `rejected:` entry citing `DECISION-004` |
| `scripts/docs_close.py`, module docstring | `Closes: BACKLOG-012` |

Left alone on purpose: the crew docs' running example (`work/b157`, the naming
tables), because the CLI derives those names and nobody pastes them; citations
of real evidence (`BACKLOG-017`, `ISSUE-014`); the `-000` example chain, which is
real documents that must validate; and test fixtures.

`skills/brief` needed nothing. Its text already used only placeholders, and under
the new reason it is where the rule matters most, because a brief is a prompt
another agent executes, one step closer to a commit trailer. No script changed
behaviour; the samples moved only by their version stamp.

## [0.40.1] — 2026-09-19

The Stop hook now sees the edits a sub-agent makes. Since Claude Code 2.1.x those
edits never reach the main transcript, and the hook read nothing else, so a
session that handed its code to sub-agents looked exactly like a session that
changed nothing — `severity: silent`, the class EXECUTION §12 ranks above a gate
that refuses.

### Fixed — a sub-agent's edits were invisible to the Stop hook

`hook_stop_scan.py` walked only the file at `transcript_path`. The CLI writes a
sub-agent's tool calls beside that file instead: the Agent tool's into
`<session>/subagents/agent-<id>.jsonl`, the Workflow tool's one level deeper into
`subagents/workflows/wf_<id>/agent-<id>.jsonl`. The main transcript records the
Agent or Workflow call and its result: of 34,409 tool calls made inside
sub-agents, 0 appear in it. Measured on one machine, over every transcript under
`~/.claude/projects/` (all written by CLI 2.1.x):

| Where the sub-agent's calls land | Files | Edit calls | Sessions with edits |
|---|---|---|---|
| Agent tool, `subagents/agent-*.jsonl` | 13 | 0 | 0 |
| Workflow tool, `subagents/workflows/wf_*/agent-*.jsonl` | 1,285 | 2,884 | 11 |

All 2,884 were invisible to the hook, and all of them sat in the nested layout, so
the obvious fix — a flat `subagents/*.jsonl` glob — would have fixed none of them.
The hook now walks every `*.jsonl` under `subagents/` at any depth. The directory
is found from the transcript's file name and from `session_id`, because the CLI
names it after the session and the two agree only while the transcript is named
after the session too. An unreadable sub-agent file hides its own edits and
nothing else. The largest tree measured, 88 MB in 199 files, reads in 0.7 s
against the hook's 30 s timeout.

Replayed today on the eight sessions, in four real docs-kit repos, whose
sub-agents made edit calls: six print the same report under both versions, and
two name a document the old version never named.

**It reads them at Stop, not on `SubagentStop`.** That event sees one agent at a
time, so the rule that keeps the hook from describing the user's own work back to
them — *a document the session also edited is never reported* — could not see a
document the parent or a sibling agent updated, and a 191-agent workflow (also
measured) would report once per agent. The event's own feedback channel is aimed
at the sub-agent that is finishing (exit 2 hands stderr back to it), not at the
person who owns the session.

### Checked, and deliberately left alone — the explain-gate

`hook_explain_gate.py` also reads transcript events, so it was checked for the
same blind spot. It does not have one, and it must not copy this fix:

- Its trigger is main-thread only: **0 of 1,298** sub-agent transcripts on the
  same machine contain an `AskUserQuestion` call, while 191 main transcripts do.
- Every hook's input carries the MAIN `transcript_path`, even when it fires inside
  a sub-agent (read from the 2.1.277 binary; `agent_id` is what marks that case).
  A question asked from inside a sub-agent would therefore at worst draw a warning
  it did not need, which is loud rather than silent.
- The evidence it accepts has to be something the user saw. Nothing a sub-agent
  writes reaches the user as a reply, so a marker line or a drawing under
  `subagents/` opening the parent's question would repeat the failure rule 1 of
  EXECUTION §8 was written after: text the user never saw, opening the gate.

A new crew check locks the asymmetry. With the gate mutated to read `subagents/`,
exactly that check goes red.

### Tests

New CI step *Stop hook sees the edits a sub-agent made*, six cases: the Agent
layout, the Workflow layout, a transcript not named after its session, another
session's sub-agents (silent), one unreadable sub-agent file (fail open), and a
document a sibling agent updated (silent). With the fix reverted, the full local
suite differs from a clean 0.39.0 baseline by exactly that step. Five narrower
mutations (flat glob, no `session_id`, no per-file fail-open, every session's
directory, sub-agent document edits dropped) each turn exactly their own case
red. `scripts/crew_test.sh` is at **140 checks**.

## [0.40.0] — 2026-09-19

Cleaning up Layer 2 is now a thing you ask for by chain, and read before it
happens. Three defects in the archiving it rests on were found on the way, all
three by running it against real repos.

### Added — `/docs-kit:docs-archive`, a chain report you approve before anything moves

`docs_close --archive` answers "which files move", one line each. A person
clearing out `20_issues/`–`23_backlog/` asks about chains — Issue → Proposal →
Decision → Backlog — and needs the three answers a flat list cannot give: which
chains are finished end to end, which will never close by themselves and why,
and what the moves do to the links around them.

`scripts/docs_archive.py` prints that as one markdown report with a fixed shape:
a before → after table per folder, then `Complete`, `Needs a decision` (one row
per reason, each with what would release it) and `In flight`, plus
`Recorded from commits` and `Links` when they have something to say. It is
**a view of the same plan `docs_close` executes**, not a second predicate. The
skill relays it verbatim, investigates only the rows it may act on, asks once,
applies, re-renders and validates.

Run against six local repos before shipping, it found a chain `Needs a decision` in
four. Three of them are real:

| repo | what the report showed that the flat list could not |
|---|---|
| lop-hoc-zalo | a promoted Issue nothing cites, named in the bodies of three other documents — it was folded into another ticket |
| long-wave-finder | an approved Decision with no Backlog item holding a three-document chain |
| BO-trading | two Decisions with no ticket, and one `rejected` that means *deferred* and carries a reopen condition |

The fourth is the `-000` example chain docs-init ships, whose Backlog item is `done`
without an audit line — reported as such, which is the right answer.

### Added — `--settle`, the declaration for the three shapes no predicate closes

An approved Decision no ticket cites, a `rejected` Decision, and a `promoted`
Issue with no successor all stay hot by rule (STANDARD §2 — the first is issue
#2's "8 of 9"). Until now the only way out was a hand `git mv`, which skips
everything below. `docs_archive.py --settle <ID> --why <reason>` moves that one
chain, sets a settled Issue to `status: archived`, and appends an audit line
that leads with the settled id. **Anything else is refused and the whole run
writes nothing** — a settle that could move an open ticket would be the one way
the kit hides unfinished work. Rejected stays out of the predicate on evidence:
the one rejected Decision in a real repo meant "deferred until a second process
is needed", and archiving it on a rule would file a live condition where nobody
reads.

### Fixed — the preview left out what the apply then moved

Report mode skipped step 2's in-memory update, so an item a `Closes:` trailer was
about to close was judged at its old status and left out of the `ARCHIVE` list —
and `--apply`, which does update, moved it. Measured on a clone of a real
executor tree: **preview 14, apply 16**. `plan()` now decides everything once
and writes nothing; `execute()` writes exactly that plan, so the two cannot
disagree. Across six real repos and seven executor trees the flat output changed
only by those missing lines (all in executor trees) and the new link summary line.

### Fixed — archiving broke the links it moved

Moving a file into `_archive/` adds a directory level, so every relative link out
of it and into it shifts by one. 0.38.0 made the validator see it (44 broken
links in one repo); nothing stopped it. Every move now rewrites each `](path.md)`
that **resolved before the run**, in both directions, so it resolves after.
Layer 1 and `92_audit/` are never written — layer 1 changes only through a
Decision, the log only by appending — so a link there is printed with its
replacement path. A link that was already broken is left for `[link]` to name.
Measured on a clone of lop-hoc-zalo archiving two documents: `[link]` notes went
**1 → 6** with 0.39.0 and **1 → 1** now.

### Fixed — a Proposal could be stranded behind its archived Decision

The Decision pass moved a Proposal only together with a Decision that was still
hot, so a Decision that reached `_archive/` first (by hand, or before its
Proposal existed) left the Proposal hot forever. It now follows. No real repo was
in that state; it is the direction `--settle` would otherwise have created.

### CI

New step *A chain report previews exactly what --apply moves*: seven chains
covering every verdict, a refused settle (a Decision with an open ticket) that
must write nothing, three settles, links out of, into and between moved files,
a layer 1 link left alone, idempotence, and `--strict` clean apart from two
planted broken links. Six mutations — dropping the preview simulation, the link
write, the layer 1 guard, the settle eligibility test, the resolves-today check,
and the refusal guard — each turn it red.

## [0.39.0] — 2026-09-12

One word, because the board could say "the merge is missing" and could not say
"nothing is missing" — and because on the way to the merge it said the opposite
of the truth.

### Fixed — the state fell BACK to `processing` the moment the work landed

`exec_state` looked for the `Closes:` trailer in exactly one place, the range
`<dev>..work/b<nnn>`. A fast-forward merge empties that range, so the instant
`crew done` landed the work, the board and the session title both reverted:

```
before the merge   e1  work/b001  BACKLOG-001  finishing  dirty=0  ticket=in-progress
after the merge    e1  work/b001  BACKLOG-001  processing dirty=0  ticket=done
```

`processing` reads "a session is on that ticket". This is the same family as the
`finishing dirty=1` defect of 0.32.0 — one tree, two sources, contradicting each
other — and it is now asked in the right order: where the closer **sits** decides
the word, and the dev branch is asked first.

### Added — `finished`, so a landed session stops reading like an unmerged one

`finishing` exists because the origin repo measured finished work sitting
unmerged for 7h18 with no board saying so. It was carrying a second job it could
not do: once `crew done` had merged, closed out and parked, nothing moved the
title off `finishing`, so a session list could not separate *still needs the
merge* from *merged an hour ago* — the one distinction the word was invented to
make. Worse, the title could not even be recomputed: a parked tree holds no
branch, `crew name` exited 1, and the Stop hook is silent on any non-zero exit.

| | Before | After |
|---|---|---|
| `crew status`, tree still held | `processing` | `finishing`, then `finished` once closed out |
| `crew name`, tree parked | exits 1: "holds no ticket" | `<repo> · e1 · b001 · finished · crew/executor` |
| title nag on a landed ticket | silent | prints the `/rename` line |

`finished` takes **both halves of a close-out** (STANDARD §6.1): the closer
reachable from the dev branch **and** the ticket reading `status: done`. The gap
between them is real — `crew done` only `note`s when docs_close cannot be
reached, which is every plain terminal with no `CLAUDE_PLUGIN_ROOT` (ISSUE-014)
— and it keeps reading `finishing`, correctly, because something is still owed.
Only the action changes there, and it is now said out loud instead of guessed at:
a parked tree cannot re-run `crew done`, so `crew name` answers `[name:unclosed]`
and names `/docs-kit:docs-sync`. A fifth word for that gap was considered and
dropped — the action differs, the reading does not.

Two invariants deliberately kept. The uncommitted-work test stays **first**, so a
merge never makes somebody's unlanded file invisible. And the ticket argument
buys nothing on its own: only a ticket whose closer is on dev and whose doc reads
`done` is named in a parked tree, so a free executor still refuses, which is what
keeps one session per ticket true.

`scripts/crew_test.sh` is at **139 checks**, nine of them new. All five that
assert new behaviour were run against 0.38.0's script first and are red there,
each for its own reason — including the `processing` fallback, quoted in the
failure as "the 0.39.0 regression is back".

## [0.38.0] — 2026-09-11

Five findings from [issue #2](https://github.com/archi-ai-labs/docs-kit/issues/2),
filed against 0.32.0 from a repo running 235 issues over three parallel executors,
plus three defects found reviewing 0.37.0 an hour after shipping it.

### Fixed — the board named one tree two ways, four lines apart

0.37.0 put `main` in the executors list and printed the **configured** dev branch
in its branch column, while the `main tree:` block above read `symbolic-ref`. A
tree parked elsewhere therefore got both of these on one board:

```
main tree:
  branch    : sidequest ≠ dev_branch 'dev' · clean
executors:
  main  dev  BACKLOG-042  processing  dirty=0  ticket=in-progress
```

Both now go through `main_branch()`. The fix is a shared reader rather than a
corrected copy, because the same function already carried a comment forbidding
one tree from showing two different dirty counts — and the branch column broke
that rule in the next paragraph.

Two more from the same review. The closing-report template told the executor to
read `declared=`/`actual=` from "the SIZE line of `crew done`"; `log_line` writes
to `$STATE/log.tsv` and has zero stdout writes, so that line was never on screen
— it now names the file and the grep. And EXECUTION §8 records, rather than
leaves to be discovered, that `--want` is exactly what the `[name:place]` guard
refuses, so the title nag is silent in the one case a nag would help most.

### Fixed — a validator that checked nothing printed OK (issue #2 §4)

`.` is a directory, so the only setup guard waved it through; `ROOT` then
resolved to the repo's **parent**, no `NN_*` folder was found, and the run ended:

```
docs-validate: OK — 0 markdown file(s) in . pass all checks
```

A pass that checked nothing, wearing the face of a clean run — and reported from
a repo where a full run takes over ten minutes, so `.` is exactly what someone
reaches for. A target with no `INDEX.md` and no `NN_*` folder is now refused. The
real tree and the default argument are asserted to still pass, because a guard
that refused those would be the worse bug.

### Fixed — concurrent feedback ids collide (issue #2 §5)

Allocation was read-then-write with no claim, and because filenames differ by
slug the "already exists" check never saw it. **Raced two allocations on a fresh
scaffold: before the claim, two files carried ONE id; after it, two.** The
reporter measured the same shape in the wild — two `FEEDBACK-002` files, 08:33
and 10:11 the same day — in the tool people use to report bugs.

`mkdir` is the primitive, the same one `crew new` uses; `flock` is not on the
portability floor. The lock lives outside the repo so one left by a hard kill
cannot be committed, and CI asserts none survives the run.

### Changed — archiving now shortens the read model (issue #2 §3)

`INDEX.md` listed archived documents with a path prefix, so the kit's own tidying
operation bought the reader nothing: measured on a fresh scaffold, moving one
Issue into `_archive/` left it at exactly 65 lines. Repos were writing their own
trimmer to get what this should have given them. Archived documents are now
counted, not listed — **70 → 67 lines after archiving five of six issues**.

- The heading keeps `(+5 archived)` and the section names `20_issues/_archive/`.
  A list that silently gets shorter reads as *nothing there* rather than *there,
  elsewhere*, which is why the reporter's own trimmer leaves that line too.
- **The trade is written into the docstring, not left to be found:** an archived
  id can no longer be located by reading INDEX, so "every id appears here" now
  covers live documents only. Archiving exists to take a document out of the
  working set; the section names one bounded folder to glob instead.
- The reporter measured 459 → 473 on their tree. **The growth did not reproduce
  here; the failure to shrink did**, and that is the substance either way.

### Added — a relative link that leads nowhere is reported, by shape (issue #2 §2)

References resolved by frontmatter `id`; nothing ever checked that
`](some/path.md)` leads anywhere. Reported from a repo with 1,011 internal links:
44 broken, run green. They broke during archiving — seven `git mv`s, each adding
a directory level — and `docs_close.sh --archive` is what moves them, so the kit
created the breakage and could not see it.

Check 7 is **soft**: NOTE by default, FAIL under `--strict`, the rule 0.28.0 set
down — a wrong name is a defect, a wrong link is one broken edge.

Resolution has four stages **because the message is the deliverable**. Measured
after the check landed: 42 broken links in a real repo, and every sampled one is
written from the repo root (`docs/22_decisions/X.md` from inside `docs/`). The
file never moved, so "that file is now at …" would have sent the reader hunting
for something exactly where they left it.

| Stage | Shape | What it says |
|---|---|---|
| 0 | resolves from the repo root | names the replacement path, verified to resolve |
| 1 | same basename elsewhere | the file moved, and where to |
| 2 | same id prefix, different name | *did you mean* — this is what catches `DECISION-010-tape-lifecycle.md` against a real file ending `-tape-retention.md`, which basename matching alone cannot see |
| 3 | nothing at all | says so plainly |

Two other repos scan clean at **0**, and a fresh scaffold raises nothing. Both
are asserted: a check that fires on everything is worse than the gap it closes.

### Documented — a Decision with no Backlog item is the rule, not an oversight (issue #2 §1)

`docs_close --archive` leaves an approved Decision in the hot set when no Backlog
item cites it, and nothing said so — the only way to learn it was to find eight
documents stuck and read the source. STANDARD §4 now states it, with the three
shapes the reporter found behind their 8-of-9, and names the trap: **a lookup
needs three routes** (the Decision id, its `proposal_ref`, and that Proposal's
`issue_ref`), because a single-route check reads *recording shipped work* as
*code shipped with no ticket*. Whether the first two shapes deserve a state of
their own is left open rather than guessed.

## [0.37.0] — 2026-09-10

### Fixed — the title check asked where you are, never where the ticket belongs

`crew name executor <nnn>` reads its three parts from git, which answers "which
tree am I sitting in". It never asked the other question. Measured on a fixture
before the change: a ticket declaring `execution: full` — a level that requires a
worktree — was named from the **main tree** and the command replied

```
the executor hat is 'namelevel · main · b077 · processing · crew/executor'
```

So a session that skipped `crew new` was told its title was correct, and went on
to edit the shared main tree, where `crew done`'s check 2 then refuses every
merge in flight. The guard now reads the ticket's `execution` field and refuses
`fast` and `full` from the main tree with `[name:place]`, naming the command that
fixes it. **It fails open on a missing field**: `execution:` is optional (§3), so
a repo that never recorded a level cannot start failing — that case is a shipped
test, not an intention.

### Added — the board counts the tree every fast-pair ticket runs in

`main` is where every `fast-pair` ticket executes (§2), but `exec_map` matches
`^<repo>-e[0-9]+$`, so the main tree was never in the executors list. Measured on
a repo whose only work was one in-progress fast-pair ticket, the board printed
both of these at once:

```
executors:
  (pool empty — scripts/crew executor add)
  note: BACKLOG-042 is in-progress but no executor holds it
```

The rig was working. The first line said nothing was running, and the second
raised an alarm about the one state the design wants — the orphan sweep looks a
ticket up by its `work/b<nnn>` branch, which a fast-pair ticket has none of, by
design. Now:

```
executors:
  main  dev  BACKLOG-042  processing  dirty=0  ticket=in-progress
  e1    idle
```

- **The branch column stays the branch.** For `main` that is the dev branch, and
  the fact that it is not `work/b<nnn>` is itself what says fast-pair, so the
  level earns no column of its own.
- **The dirty count is plain porcelain**, the same number the `main tree:` block
  reports. One tree carrying two different dirty counts on one board would be
  worse than the gap this closes.
- **The orphan note still fires for `fast` and `full`**, and for a ticket with no
  `execution` field at all. Both are shipped tests: a fix that silenced a real
  signal to quiet a false one would be a trade, not a repair.
- Two open fast-pair tickets are both listed and called out, because each is
  meant to be committed in the same bout (§2).

### Added — a session that ends with the wrong title is told so, once

The session title is the only place this model is visible from outside a session.
`crew status` derives every state from git, so the board is right whatever the
title says; the user's session list is not. An executor moves from `processing`
to `finishing` the moment it writes the trailer, and re-running `crew name` there
— step 4b of the hat — was reported as the step most often skipped, so sessions
ended reading as work still in flight.

`hook_title_nag` is a third hook on `Stop`, warn-only like the other two (§8). It
prints both halves and the `/rename` line:

```
crew: this session's title no longer matches what git says.
  now  : nagsmoke · main · b043 · processing · crew/executor
  true : nagsmoke · main · b043 · finishing · crew/executor
```

**It does not re-derive the grammar.** `crew name` gains a `--want` flag that
prints the computed title and nothing else, and the hook only compares strings —
the CLI carries a comment forbidding anything else from spelling the three parts
out again, and a hook that quietly disagreed with the command would be the worst
possible way to break it. Silent on a non-crew title, on a repo with no
`scripts/crew`, and whenever `--want` refuses, which is what the new `[name:place]`
guard makes reachable.

### Added — one shape for handing a ticket over, and one for handing it back

Both hats grew a fill-in template, because a handoff written freehand differs per
planner and the receiving session cannot ask anyone what was meant.

- **`planner`** gets the handoff block, and an explicit list of what NOT to copy:
  the six-step loop, the title grammar and the lock rules all arrive through
  `scripts/crew role executor`, and copying them costs context twice and drifts
  when the hat changes. Source files are named by path, never pasted.
  `scripts/crew new <nnn>` is the one deliberate exception to that rule, for the
  reason the first entry above measures.
- **`executor`** gets the closing report: five sections, tables, with the numbers
  taken from what the tooling already measured — sha and trailer from the commit,
  `declared=`/`actual=` from `crew done`'s `SIZE` line, lock time from its
  `released lock` line. The flow drawing uses the kit's own ```` ```flow ```` fence
  rather than ad-hoc ASCII. Two fields are deliberately never blank: **PR** says
  "none — crew merges directly", because an empty field reads as *forgotten*
  rather than *by design*, and **to prod** always appears, because dev and prod
  are the pair most often confused.

## [0.36.0] — 2026-09-10

### Added — the board says which branch the whole pool is sitting on

`crew done` merges onto whatever the main tree has checked out. Its check 1 refuses when
that is not the dev branch and its check 2 refuses when the tree is dirty — and until now
both were reachable only by starting a merge and reading the refusal. The main tree was the
one checkout nothing on the board listed: executors show their branch, the main tree showed
nothing at all, so "are we still on dev?" had no answer short of running `git status` by hand
in another window.

```
main tree:
  branch    : dev = dev_branch · clean
  vs remote : 2 ahead, 0 behind origin/dev
```

- **It prints the branch NAME, not only a verdict.** Whether sitting on another branch is
  deliberate is the one thing the board cannot know, so it reports and the reader judges.
- **"In sync" is two different questions and the label says which one was answered.** On the
  dev branch the comparison is against the remote; on any other branch it is against dev
  itself, because there the question is "is this work already in dev". A branch with no
  upstream prints that fact rather than a zero that would read as *in step*.
- **The dirty count is check 2's, not the executor rows'.** Executor rows use `own_files()`,
  which filters the provisioned payload by name — `briefs` unconditionally, plus everything
  in `copy` and `link` — because a freshly built executor would otherwise look like it had
  started work. Check 2 counts every uncommitted file there is. A board that filtered here
  would report a clean tree and then let the merge refuse, so this one uses plain
  `status --porcelain`. That distinction is a check of its own, and the mutation that swaps
  the two turns it red.
- **One arrow, and only when a merge would actually be refused**, naming the checks by the
  same numbers `crew done` prints so the board and the refusal never say different things. A
  tree on dev and clean draws no arrow at all.

### Changed — `crew-init` asks for the two branches on their own, and says what each one costs

The interview already collected a dev branch and a prod branch, but as two bare names inside
a list of four questions, with the detection rule unstated. A user picking from bare branch
names is guessing. These two answers are not settings — they are where work lands — so they
now get their own step (1.5, ahead of role readiness, which reads the prod answer).

- **The question states the consequence.** `dev_branch` is what every executor cuts
  `work/b<nnn>` from and what `crew done` merges back into, and the main tree must hold it or
  the merge refuses. `prod_branch` is what devops holds, advanced only by `/release` with
  `--ff-only` so its history stays a prefix of dev's, never taking a direct commit.
- **The options are the repo's real branches with their evidence** — last commit date and
  upstream, with the currently checked-out one marked — and the suggestion says which rule
  produced it rather than appearing from nowhere.
- **A one-branch repo is a real answer**, and saying so out loud stops the equal values from
  later reading as a mistyped config. Naming a branch that does not exist either creates it
  in front of the user or is recorded with the warning that `crew status` will keep printing
  the gap — the §9.3 error class again.

Suite **100 → 109 checks**. Three mutations — never citing check 1, filtering the dirty count
through `own_files()`, comparing against the wrong reference — each turn exactly their own
check red.


### Fixed — the subfolder rule and the audit rule, reconciled on the way in

0.34.0 put navigator reports under `92_audit/reports/` because a report beside `LOG.md`
that merely *named* an open Backlog id made that item close with no audit line. 0.35.0 then
narrowed what `audit_ids` counts to a line whose ref column **leads** with the id, which
retires the prose half of that trap. Shipping both together made the guard test go red on
exactly that point: it built its report from a prose mention and measured `flat=1 sub=1`
where it asserted `0` and `1`.

The subfolder still earns its keep, so the fixture now traps the way a real report does —
by quoting the log as an audit-shaped row. Measured after the change: `flat=0 sub=1`,
109 checks green. `STANDARD.md` §4 lost the claim that *naming* an id suppresses the line
and says *an audit-shaped line leading with* one does.
## [0.35.0] — 2026-09-10

### Fixed — a ticket that was *mentioned* in the audit log closed without an audit line

`docs_close` skips a completion it has already recorded, and `audit_ids` decided that by
containment: any `BACKLOG-nnn` appearing anywhere in any `*.md` directly under `92_audit/`
counted. Mentioned and recorded are not the same thing, and the gap between them is silent.

**Measured on a real repo, 2026-09-10.** An audit line written when a Decision was approved
named, in its ref column, the two tickets that Decision **opened**:

```
… | Duyệt PROPOSAL-008 thành DECISION-008, mở BACKLOG-015 và BACKLOG-016 | DECISION-008 (PROPOSAL-008, ISSUE-023, BACKLOG-015, BACKLOG-016) | … | …
```

From that moment `need_audit` was False for `BACKLOG-016` forever. Reproduced on a fixture:
a later `Closes: BACKLOG-016` trailer flipped `status: done`, appended **nothing**, and
reported `CLOSE BACKLOG-016 — status -> done`. There is no missing word in that line to
notice, no warning, and no exit code — it reads exactly like a correct close-out while
STANDARD §6's completion trigger goes unmet. That is the `severity: silent` class EXECUTION
§12 ranks above a refusal.

**A line records a completion when its ref column *leads* with the id.** That is the shape
this script writes (`BACKLOG-001 (DECISION-000)`) and the shape people already write by hand;
STANDARD §4 now says so outright, because a convention a script depends on is not a
convention any more.

The rule was chosen by measuring three candidates against sixteen real finished tickets
rather than by argument:

| Candidate | Finished items still recognised | Poisoned id cleared |
|---|---|---|
| id anywhere in the ref column | 16 of 16 | no — it is in the ref column |
| ref column **and** a commit sha in `why` | 2 of 16 | yes |
| **id leads the ref column** | **16 of 16** | **yes** |

The sha rule is the one worth naming, because it looks right and is not: hand-written audit
lines are explicitly valid (§6.1) and carry no sha, so it would have appended fourteen
duplicate lines on the first run. On the repo the defect was found in, the fix changes the
recorded set by exactly one id — the poisoned one — and nothing becomes newly recorded.

- **Both failure directions are now loud.** A line written in some other shape is not
  recognised, so the script appends its own line naming the commit — a visible extra record
  instead of a silent missing one. The ceilings are written into the function rather than
  left to be discovered: a literal `|` inside the *what happened* column shifts the fields,
  and an id recorded as a chain member of another line is not seen.
- **Both audit-line shapes are honoured.** The bare five fields of §4, and the same fields
  wrapped in pipes as a markdown table row. Stripping that wrapper is not cosmetic — keeping
  it shifts every column by one, so *what happened* would be read as the ref. That shape was
  already in the test suite and is now asserted on purpose.
- **A line is only a record if it leads with its date.** A table header, a separator row, or
  a planning table in the same file has a ref-shaped third field; the date is what separates
  a record from a row that merely looks like one.
- **`archive` gets stricter in the safe direction.** Step 6 refuses to archive a done item
  whose audit line is missing, and it reads the same set — so an item whose only trace was a
  mention now stays in the hot folder instead of being filed away untraceable. Behaviour on
  both real repos is unchanged in every mode.
- **The glob stays non-recursive and stays a glob.** Non-recursive because a crew repo keeps
  periodic reports in `92_audit/reports/` precisely so prose full of ids cannot reach this
  function; a glob rather than `LOG.md` alone because a repo that splits a long log by year
  still has real records in the older file.

Numbered 0.35.0 because two releases were already in flight when this was written: 0.33.0
(the `docs-init` product doc) sat uncommitted in the main tree and 0.34.0 (the `navigator`
hat) on its own branch. This fix depends on neither and can land in any order; only
`CHANGELOG.md` and `plugin.json` will conflict, and the navigator release relies on the
`92_audit/reports/` subfolder staying outside this function's non-recursive glob, which it
does.

New CI step, **`A mentioned id is not a recorded completion`**, known-bad case first: the
mention must not suppress the line, then a hand-written line, a table-shaped line, and prose
that must not count. Five mutations — reverting to containment, accepting any id in the ref
column, demanding a sha, keeping the wrapper pipes, dropping the date guard — each turn it red.

## [0.34.0] — 2026-09-10

### Added — `navigator`, the hat that keeps the plan and the work in the same story

Crew had five hats and no one of them owned the plan. `docs/00_roadmap/roadmap.md` is
Layer 1, and STANDARD has always said it is "kept aligned with approved Decisions" — but
alignment was nobody's job, nothing compared the roadmap with the Backlog, and so the
column could rot without a single check going red.

**Measured on the origin repo, 2026-09-10** (one repo on one day — one data point, and it
is labelled as one in EXECUTION §11). `roadmap.md` had not changed in **10 days**. In those
same ten days **10** commits carried a `Closes:` trailer, **29** audit lines cited a Backlog
id, and **5** `DONE` lines landed in `log.tsv`. The `## Now` column named four tickets:
**4 of 4 were already `done`** and sitting in `_archive/`, and **neither** of the two open
tickets appeared in any column. Every check in the kit was green throughout. The planner hat
was worn for all ten days, which is what rules out folding this into the planner — attention
there is per ticket, and nobody reports drift against tickets they cut themselves.

The second measurement fixes the boundary rather than the need. `BACKLOG-017` on that repo is
direction work — a market survey and a six-month roadmap — pushed through the Backlog as a
code ticket: `scope_files: 0`, three deliverables inside the gitignored `briefs/`, and the
ticket itself telling the executor **not to close it** because the owner has to approve the
report first. A ticket the ticket system cannot close, holding a slot in the single intake,
whose output dies with the session. Under the new hat that same work is a file in
`92_audit/reports/` plus a refresh of `## Next`, and no ticket at all.

- **The constraint is `writes no Backlog item, takes no ticket`**, and it protects one seam
  from both sides. Forward: the planner stays the only writer of `23_backlog/`, so the
  roadmap cannot become a second ticket system and ids keep being allocated in one place.
  Backward: the hat that measures the drift must not be the hat that can erase it by
  rewriting the ticket — the planner's 871-second rule read from the other end. What the
  navigator wants done enters through an **Issue**, the door the tester already uses.
- **One writer per document.** `00_roadmap/roadmap.md` belongs to the navigator the way
  `23_backlog/` belongs to the planner. `planner.md` gains the matching prohibition and, in
  exchange, a step 0: read `## Next` top-down before choosing what to ticket. A ticket cut
  outside that column stays perfectly legal and simply gets counted — `crew report` prints
  `off-roadmap`, and an open ticket the roadmap has not caught up with is a **measure of
  unplanned work, not a fault**. The four columns do not share one door either: `## Now`
  mirrors ticket status and costs one audit line, `## Next` / `## Later` need an `ISSUE-` or
  `DECISION-` id, and `## Explicitly not doing` moves **only by Decision**, because putting a
  line there ends a discussion and taking it out reopens one.
- **`scripts/crew report [<period>] [--write]`** — the same rule that made the merge a
  command (§6), applied to the report: one re-typed from memory keeps the story and loses the
  numbers, and the numbers are the only part that can contradict the story. It measures
  landed tickets, audit lines, `crew done` count, declared-vs-actual size calls, lock wait,
  the `## Now` comparison, open tickets in no column, and plan bullets carrying no id. The
  window runs from the **previous report's commit**, not from a calendar subtraction, so a
  report written late still closes exactly where the last one ended — nothing double-counted,
  nothing lost between two reports. `--write` fills the measured section and leaves every
  judgement section empty; crew never authors prose about the project. It **refuses an
  existing file** (`[report:exists]`), because a report here is append-only and a correction
  is a new section at the end.
- **A `direction:` block on `crew status`**, two lines, derived from git and `docs/`, no state
  file and no config key. It reports the column against the Backlog and whether this ISO week
  has a report, and it draws an arrow only for a state something acts on — 0.32.0's rule. The
  quiet form has no arrows at all. `report : none due` when the window holds no landed ticket,
  so a quiet week owes nobody anything: **the cadence is derived from work, not configured**.
  With `navigator` in `roles_absent` the block is absent entirely and the existing
  `role ... declared absent` note is its only trace.

**Reports live in `92_audit/reports/`, and the subfolder is load-bearing.**
`docs_close.py::audit_ids` reads every `*.md` **directly under** `92_audit/` and treats any
Backlog id it finds there as a completion already recorded. So a report beside `LOG.md` naming
an open ticket makes that ticket later close with **no audit line and no message** — the
`severity: silent` class EXECUTION §12 says outranks a refusal. Reproduced on a fixture both
ways before a line of this release was written: flat printed `status -> done` alone, the
subfolder printed `status -> done, audit line`. Both halves are now a check. The same trap
survives in `LOG.md`'s own `ref` column, which is why a navigator's audit line cites the
report's **path** and never an open id, said out loud in `navigator.md`, `roles.md` and
STANDARD §4. **The underlying containment check is still wrong and is deliberately not fixed
here** — narrowing it changes what closing a ticket means, which deserves its own release; on
the origin repo `BACKLOG-016` is already in that state today.

**What this release deliberately does not do.** No new folder (the profile axis, the 12/17
counts and `docs-init` all stay put) and no renderer change — `docs_render.py` reads
`92_audit/LOG.md` only, so reports are reachable from `changes.html` through their audit line
until someone draws them. No hook: hooks read events and a calendar is not one. No monthly nag,
because four weekly lines already name the gap. And **no line in the CLAUDE.md crew snippet**,
which stays at 2379 of its 2400-byte cap — the hat is typed by a human and the reminder lives
on a board sessions are already told to run, so spending the last 21 bytes there would have
forced a cut elsewhere for nothing.

`crew_scaffold.sh` needed no code change at all: it globs `templates/crew/commands/*.md`, so
`navigator.md` stamps itself and `--skip navigator` already worked. Both halves of that claim
are asserted rather than assumed. `/docs-kit:crew-update` carries the hat into a repo that
already runs crew; because it never interviews, the hat arrives on, and the first
`crew status` after it will very likely name a stale column and a missing report — drift that
was already there. Crew test suite **80 → 100 checks**, and the four new mechanisms were
mutation-tested: reverting each one turns exactly its own check red.

## [0.33.0] — 2026-09-10

### Fixed — `docs-init` writes the Product doc, and the validator says so until someone does

`01_products/` was the one folder in the tree that no step of `docs-init` ever wrote to. Step 3
grounds layer 1 in the real source and fills `02_architecture/`, `03_business-logic/` and
`04_api/` from the code; the word "product" appeared twice in the whole 17KB skill, both times
naming the product doc as a *destination* for a ```` ```flow ```` block, never as something to
write. So every repo scaffolded by this plugin kept `example-product.md` exactly as it shipped.

**And it kept it invisibly, which is the part that matters.** Measured on a fresh scaffold
(`--owns data,endpoints`) before anything was changed: `docs_validate.sh` printed
`OK — 15 markdown file(s) ... pass all checks`, `current.html` listed **Example product** under
Products three times over, and `INDEX.md` — the read model the next agent trusts instead of
globbing the folder — reported `## 01_products — 1`. Nothing in the kit was lying; the seed
carries all six required fields (§4), filled with the sentences describing what to write there,
so every check the validator had was satisfied by a file that describes nothing.

**Why the fill step was missing is not an oversight worth papering over.** `components` and
`data_flow` are read out of the source, which is why Step 3 can insist on reading before
writing. `users` and `success_metric` are written down in no repo — they are an answer only a
person has. There was nothing for a "read the source and fill it" step to read, so no step got
written, and the skill went quiet instead of asking.

**Step 3.5 asks.** It drafts `name`, `problem` and the two scope lists from what the repo does
state about its own purpose — the root `README.md`'s opening paragraph, the manifest
`description` — which is a different source from the README's claims about how the code is
built that item 2 of Step 3 forbids. Then it puts the two unreadable fields in the same
AskUserQuestion dialog as the yes/no, with two or three answers the code makes plausible and
free text beside them, because a trickle of dialogs is how a user stops reading them. On yes it
writes `<slug>.md` and **deletes** `example-product.md`; keeping both leaves the renderer
listing a product nobody has. On silence it ends the turn, like every other layer 1 write in
this skill.

**`NOTE [seed]` is the half that survives the user saying no.** One informational line while
`01_products/` holds nothing but the example — never failing, not even under `--strict`,
because on day one the seed IS the correct state and a check that fails a fresh scaffold is a
check people switch off. It reads two signals, not one: byte-identical to the shipped template
(the same test `folder_has_docs` uses for `NOTE [profile]`), **or** `name:` still carrying the
template's own `"Example product"` — which is the case a byte compare misses, since renaming
the file and editing one line makes it new bytes under a new name that still describes nothing.
An empty `01_products/` reports the same thing, because deleting the example is not writing a
product. The line surfaces in `docs-check` and in every `docs-sync`, which reads the validator's
NOTE lines rather than its exit code.

Scope, deliberately: `00_roadmap/`, `30_conventions/` and `93_qa/` also ship seeds nobody fills,
and they are left alone. Those are free-form documents whose seed is visibly a seed — a `>`
blockquote telling you what to write. `01_products/` is the only *typed* folder whose seed
satisfies its own frontmatter contract and is rendered as real content downstream.

## [0.32.1] — 2026-09-10

### Fixed — a figure wider than the column now shows the scrollbar it depends on

`svg_size` draws a wide figure at its natural size and lets `.plot` scroll it, on the rule
that shrinking to fit is what turns a busy diagram into an unreadable one. The scrolling was
real — `overflow-x: auto` has been on `.plot` throughout — but on macOS the scrollbar is an
overlay: it is invisible until something scrolls, and a figure gives no other sign that it
continues past the right edge. So a reader saw a diagram cut off at a hard vertical line and
read that as the whole diagram.

Measured on a real project page (`lop-hoc-zalo`, 15 components) rather than a fixture: **six
figures on one page overflow the 838px column**, hiding 428, 811, 898, 294, 61 and 3 pixels.
The widest is a flowchart at 1756px, more than twice the column; the ERD is 1286px and loses
its five right-hand tables. None of that was reachable without knowing to try.

`.plot` now carries a styled `::-webkit-scrollbar` — which is also what stops the overlay
behaviour and gives the track real layout height, verified at 11px — plus `scrollbar-width`
and `scrollbar-color` for Firefox. The thumb is draggable, and its length reports how much of
the figure is off-screen: on that 1756px flowchart it fills 47% of the track. A figure that
fits the column generates no scrollbar and is untouched.

The rule is mirrored in `design/design-system.html`, which is the visual contract the
renderer's own docstring points at.

## [0.32.0] — 2026-09-09

### Fixed — an executor is free when its tree is clean, not merely when it holds no branch

One defect, read at both ends of a ticket's life: the state of an executor was derived from
the branch alone, and the files sitting uncommitted in the tree were reported in a column
beside it rather than being part of the answer. Both halves were reproduced on a fixture
before anything was changed.

**A ticket closed while part of its work never landed.** With the `Closes:` trailer written
on an earlier commit and one file still uncommitted, `crew status` printed
`finishing dirty=1` — two columns contradicting each other — and `crew done` then ran to
completion: the merge landed, `docs_close` flipped the ticket to `status: done` and appended
an audit line citing a sha, and the file was still in the executor when the command
finished. The leftover check that names such a file already existed, but it ran at the very
END of `crew done`, as the park refusal, which is long after the ticket has been recorded as
complete. That test is now **check 0**, in front of the merge, for the reason step 2 already
gives: it tests exactly what is about to land, and a dirty tree means what lands is not what
the session has. `exec_state()` gained the matching precondition — nothing reads `finishing`
while the tree still owns work — so the board, the session title and the command agree.

**A parked tree handed one ticket's files to the next ticket.** `exec_free()` matched any
worktree at a detached HEAD. A tree parked by hand — which is exactly what `crew done` tells
the operator to do when its own park refuses — still carried the finished ticket's
uncommitted file, read `idle`, and was handed to the next `crew new`; `git switch -c` then
carried that file onto the new branch, one `git add -A` away from being committed there.
Free now means detached **and** clean. A tree that fails the second half drops out of the
pool, so `crew new` grows instead, which is already the designed answer to "nothing is free"
— never a silent handover of somebody's work.

`unclean` is the fourth board word, and it earns one by the rule the other three obey:
something acts on it. Such a tree is out of the pool until someone clears it, and without
the word the pool would grow with no reason visible on the board. The rule is deliberately
**not** applied to the main tree, where a fast-pair session works: that tree is shared, and
`crew done` leaves writes there every run — `docs_close` flips the status and appends the
audit line without committing either — so reading dirtiness as "still working" would pin
every fast-pair session at `processing` forever. The main tree keeps its own guard, check 2.
The existing suite caught that over-reach as a red test before it shipped.

`own_files()` is now the single definition of "what counts as somebody's work", and the park
refusal reads it too, so the check at the start of `crew done` and the one at its end cannot
disagree. Six tests were added, each on a known-bad case first and asserting the reason tag:
80 checks, all green.

## [0.31.2] — 2026-09-09

### Changed — the manifest description says the crew layer exists

`plugin.json`'s description listed `docs-init`, `docs-sync`, `docs-check`, `docs-render` and
`brief`, and stopped there. That was accurate at 0.25.0. The crew layer has shipped since
0.26.0 and is now four more skills, its own execution model in `EXECUTION.md`, and two of
the four hooks — so anyone reading the manifest in `/plugin` or in the marketplace saw no
sign of half the plugin. The same text also claimed two warn-only hooks; `hooks.json`
registers four (`explain_gate` and `resource_guard` on `PreToolUse`, `architecture_warn` on
`PostToolUse`, `stop_scan` on `Stop`).

The description is now in two halves, docs and crew, and matches the catalog entry in
`archi-ai-labs/agent-marketplace` word for word — the two had drifted, and a reader has no
way to tell which one is current. `worktrees` and `parallel` join the keywords, since that
is what someone looking for the crew half would search for.

Metadata only: no script, template, skill or hook changed. It needs a version of its own
because the plugin cache is keyed by version, so a description edit that does not bump
never reaches an installed copy.

## [0.31.1] — 2026-09-08

### Fixed — a fast-pair session reads like every other one, and `crew done` can find its closer

Two holes that 0.31.0's own rules made visible.

**A fast-pair ticket had no place in the title.** 0.31.0 gave every executor session four
parts, `<repo> · <place> · b<nnn> · <state> · crew/executor`, but `crew name executor` only
knew how to fill `<place>` from a pooled worktree. A fast-pair ticket has no worktree and no
work branch by design (EXECUTION §2), so it fell through to the old three-part grammar
`<repo> · b<nnn> · crew/executor` — which is the shape a planner session uses, so the two
roles read the same in the session list. The place is now `main`, and the state is derived
the same way it is in the pool. Because a fast-pair commit lands straight on the dev branch
rather than on `work/b<nnn>`, `pair_state()` looks for the `Closes:` trailer there instead;
`has_closer()` is the one helper both states call, so the board and the title cannot drift
apart. `crew new` on a fast-pair ticket still refuses to build a tree, but it now prints the
title to set before it dies, and `crew name executor` with no number refuses rather than
guessing — a session belongs to one ticket, whichever tree it runs in.

**`crew done` skipped the close-out on every plain terminal.** The fallback that locates
`docs_close.sh` searched for a *directory* named `docs-kit`. The marketplace cache nests a
version between the two — `.../cache/archi-ai-labs/docs-kit/0.29.0/scripts/docs_close.sh` —
so joining `scripts/docs_close.sh` onto the directory it found never resolved. Measured on
the author's machine: the search returns exactly one base, and that base holds no
`scripts/` at all, while six real copies sit one level below it. `CLAUDE_PLUGIN_ROOT` is set
inside a plugin invocation but unset in a terminal, so the fallback is what runs, and the
trailer was found and then quietly abandoned to the `not reachable` note. The search now
looks for the file, takes the highest version via `sort -V` (plain `sort` where `-V` is
absent, per the bash 3.2 floor), and is exercised by a test that builds the nested cache
shape and asserts the close-out lands with no env var set. Every earlier close-out test
passed `CREW_DOCS_CLOSE` in by hand, which is how this shipped in the first place.

74 crew checks, up from 73.

## [0.31.0] — 2026-09-08

### Changed — an executor is a place, not a ticket

The crew layer built a worktree per ticket and destroyed it at `crew done`. The origin
repo's own logs say what that bought. Across the whole life of the project **4 trees were
built for 15 tickets**, at a total provisioning cost of **49 seconds** — and **zero**
Claude sessions ever ran inside one of them (24 project directories under
`~/.claude/projects/`, none of them a `-b<nnn>` tree). A tree whose name changes with
every ticket cannot hold a session that outlives a ticket, so the isolation the tree
exists for was paid for and never used. Meanwhile the one attempt at real parallelism —
two trees created **1 second apart** — was serialised by a single `dev-server` lock for
**30.7 hours**.

So the tree stops being addressed by the ticket:

- **`crew executor add`** creates `../<repo>-e<k>`, provisions it once, and parks it at a
  detached HEAD on the dev branch. The default pool is two, plus the main tree for
  `fast-pair`. Pool size is the planner's call, never an executor's reflex.
- **`crew new <nnn>`** finds a free executor and opens `work/b<nnn>` there. A pool size
  is a guess, so it must not block a ticket: with nothing free it **grows the pool by
  one**, logs a `GROW` line, and warns — never refuses — past the reader ceiling.
  Shrinking back is the deliberate act, and it is one command because an automatic
  ratchet otherwise only turns one way: **`crew executor prune [floor]`** removes idle
  trees down to a floor (default 2) and keeps every executor still holding a branch,
  naming it. `crew executor rm <k>` removes exactly one and refuses while it holds a
  branch.
- **`crew done <nnn>`** merges exactly as before, then **parks** the executor instead of
  deleting it: detach back onto dev, keep the provisioned payload. The refusal that
  protected uncommitted work is unchanged — an untracked file crew did not put there
  keeps the executor on its branch and gets named.
- **The ticket↔executor pin is the checked-out branch**, not a registry file. Git already
  stores it and refuses to check one branch out in two trees, so nothing can disagree
  with it. `crew status` reads that pin; nothing writes it.

Keeping the payload is the saving and also the new hazard, because a ticket that moved a
lockfile would leave the next one testing against the wrong tree. `crew new` therefore
re-runs `setup_cmd` when a `resetup_when` file differs from the one that executor was
last set up with, and skips it when none did — both branches are tested, and both go red
under mutation.

Session titles follow the tree: `<repo> · e1 · crew/executor`, set once, because the
session now spans many tickets. The ticket grammar still resolves for anything outside
the pool.

**Migrating:** a repo updated from an older version has no pool, so `crew new` refuses
until someone runs `crew executor add`. Any surviving `-b<nnn>` tree still holds real
work — `crew status` names it, and landing or removing it is a human's call.

### Fixed — two read-then-write races, one of them older than this release

Neither is visible by reading the code, so both were measured and both are now raced in
CI. **`crew new`**: three concurrent claims against a pool of two landed *one* ticket in
4 runs out of 5, left the second executor idle, and left a branch held by nobody — a
command that had already printed success had its tree switched out from under it. The
claim is now a `mkdir` mutex around "who is free" through "the branch is checked out",
released on every exit path; provisioning stays outside it.

**`crew lock acquire`** (present since 0.26.0): two concurrent acquires on one resource
**both reported success in 5 runs out of 5** while the lock file recorded a single owner,
so two sessions each believed they held the rig — the exact failure the lock exists to
prevent. The write is now the test, via `O_EXCL` (`set -C`); the file format is unchanged.

Also: the crew `CLAUDE.md` block is now under the always-loaded ratchet (cap 2400 bytes),
alongside the two files 0.30.0 capped. It caught this release's own growth and was cut
back rather than the cap raised.

## [0.30.0] — 2026-09-07

### Changed — nothing may ask for a `docs-sync` except the hook that knows

The `CLAUDE.md` block docs-init writes ended with *"any session that changed code ends
with `/docs-kit:docs-sync`"*. That block loads in **every** session of the repo, so it
outranked every mechanism built to answer the same question more precisely. Measured
across 310 recorded session transcripts: **35** ran in a repo where the Stop hook may
fire at all, and it fired in **1** of them. The sentence fired in all 35.

The first reading of that number was wrong and is worth recording. A plain grep for
the hook's message across every transcript returns 5, but 4 of those sit in the
docs-kit repo itself, where the string appears in test output rather than in a real
fire. The denominator has to be sessions whose recorded `cwd` is a docs-kit repo, not
every session on the machine.

A sync is owed when the hook names a document, or right after a Decision is approved.
Nowhere else. The block says that now, and STANDARD §8 forbids any rule from saying
otherwise.

The same block also told people to flip `status: done` and write an audit line by hand
when a Backlog item finished — a rule that predates 0.25.0, when `Closes: BACKLOG-NNN`
in the commit message made both deterministic. It now points at the trailer, which is
the author saying it once instead of twice.

The block went from 2,874 bytes to 1,683. Everything cut already lived in
`docs/README.md`, which its first line points at: the language rules, the lane test in
full, and the paragraph on reading `INDEX.md` cheaply.

### Added — a ratchet on the surfaces a person actually pays for

Between 0.14.0 and 0.29.0 the documents a repo holds stayed small while the rules a
person must hold roughly tripled — `STANDARD.md` 31KB → 67KB, the per-repo digest
4.3KB → 12KB — in commits that each looked like an improvement on its own. Nothing
watched the total, and the only signal was a user saying the system had become too
much to keep up with.

CI now caps the three surfaces that are paid for by a person or by every session:

| Surface | Cap | Why it is capped |
|---|---|---|
| `templates/claude-md-snippet.md` | 1,800 | loaded in every session of every repo |
| `templates/docs/README.md` | 12,200 | the 30-second digest, read per repo |
| sum of skill `description:` fields | 3,500 | the only part of a skill always in context |

Adding to a capped file means cutting something else first. The cap is a ratchet and
not a judgement — it cannot tell a sentence that earns its place from one that does
not — so raising it to make a commit pass defeats the entire point. `STANDARD.md` is
deliberately uncapped, because it is read on demand rather than loaded every session.

### Added — `docs-upgrade` refreshes the `CLAUDE.md` block

`docs-init` wrote that block once and nothing ever updated it, which is how repos kept
a sync rule that predates the hook. `docs-upgrade` now compares it against the current
template and offers to replace the text between the markers, with consent, reporting
which triggers were dropped or made conditional rather than showing a prose diff.

## [0.29.0] — 2026-09-05

### Changed — an Issue leaves the hot set when its chain finishes, not when it fails

`docs_close.sh --archive` held four terminal predicates. Three were derived from the
chain; the fourth read a field, and the field said the wrong thing. An Issue was
archived at `status: archived`, which means **a person dropped it** — so a completed
full-lane chain archived its Backlog item, its Decision and its Proposal, and left the
Issue sitting in `20_issues/`. The folder shrank when work was abandoned and grew when
it succeeded.

An Issue at `promoted` is now terminal once every successor it produced is terminal:
the Proposal whose `issue_ref` names it, every Backlog item whose `source_ref` cites
it, and both when it fed both. `archived` keeps meaning exactly what it meant, so this
is a second way out of the folder rather than a redefinition of the first.

**The two refusals are the load-bearing half.** An Issue at `promoted` with no
successor anywhere is never archived: that is a broken chain, not a finished one, and
the least-read folder is the worst place to hide it — the validator's `[ref]` check
owns that case. And the Issue pass reads the run's own pending set rather than the
filesystem, because under `--apply` the Proposal has not moved yet at the moment its
Issue is judged.

Derived rather than declared, for the reason the neighbouring code already gave in its
own comment: a "chain complete" field would be a second thing to keep true. Adding a
fifth status was the alternative, and it was rejected on the same grounds plus the cost
of widening an enum that the validator, the four board columns and the Issue template
all have to agree on.

### Fixed — a ref match that was a prefix match

`did in fm_str(d, "source_ref")` made `DECISION-001` match inside `DECISION-0012`. Ids
are a prefix plus **three digits or more** (§3), so this was reachable, and it would
have archived one chain on the strength of another's completion. Every ref read in step
6 now goes through `cites()`, which matches whole ids. The new CI step asserts it with
an `ISSUE-0012` that completes while `ISSUE-001` is still open.

### Documentation

STANDARD §2 states both ways an Issue can leave, and why only one of them is a
declaration. The `docs-sync` skill's step 6 lists the derived case alongside the
others. `docs_close.py`'s module docstring names the new predicate.

The Issue, Proposal and Decision behind this change are recorded at
[archi-ai-labs/docs-kit#1](https://github.com/archi-ai-labs/docs-kit/issues/1) — this
repo does not run its own `docs/` tree, so the chain lives on the issue tracker.

**Deliberately not fixed:** a Decision with `outcome: rejected` still never archives,
and neither does the Proposal behind it, because step 6 requires `approved` before it
considers anything. A rejected chain has finished just as completely. It is the same
defect shape and a different question, so it gets its own Issue.

## [0.28.0] — 2026-09-02

### Changed — a wrong name fails, a wrong link warns

The validator had one severity, so a dangling `*_ref:` stopped a run exactly as hard
as a duplicated `id:`. Those two are not the same defect and were never worth the same
reaction, and treating them alike made the strictest rules the ones people worked
around.

`docs_validate.sh` now reports at two levels, and the line between them is **what a
wrong one costs to notice**:

- **A wrong name silently merges two different things.** A duplicate `id:` makes every
  reference to it ambiguous and none of them look wrong. A missing `id:` leaves a
  document nothing can point at; an `id:` prefix that disagrees with its folder breaks
  the convention the folder is read by. Nothing downstream recovers from these, so they
  still `FAIL`.
- **A wrong link is one broken edge.** It is visible to the first person who follows it,
  harmless until then, and the document around it still reads correctly. These print as
  `NOTE` and the run passes: empty and dangling refs, a Backlog item with no
  `source_ref`, a required field other than `id`, a Proposal with no "Alternatives
  considered", an `amended_by` citing a Decision that does not exist, a `service:` that
  joins to nothing, and an anchor whose path has moved.

`--strict` turns every soft finding back into a `FAIL`. That is the mode for CI, and
the default is the mode for working. Nothing was deleted: every check that ran before
still runs, and every finding is still printed.

**The evidence, and what it does not show.** Two things were measured, and they argue
differently. Every failure the old validator produced across two real repos — 7 of 7 —
was a false positive from the duplicate-component check, fixed below rather than
demoted. Separately, one of those repos has an empty `23_backlog/` whose README states
the reason outright: `source_ref` must resolve to a Decision or an Issue, most of its
workstreams have neither, so the work was written into the roadmap plan instead. That
is a blocking rule being routed around, which is the case for demoting it. It is not
evidence that a `NOTE` gets acted on, and DESIGN-NOTES §2.9 records that gap rather
than assuming it away.

### Fixed — a component named twice is not a component declared twice

The duplicate-component check keyed on the name alone, so `flows.md` re-listing the
seven components `architecture.md` declares produced seven `FAIL [ref]` lines. Naming
a component in a cross-cutting flow document is not optional — that is what a flow
document is — and the check was calling the standard's own layout a violation.

It now keys on **name plus backticked path**, and fires only when one name carries two
different non-empty paths. That is the case that is genuinely ambiguous, because edges
and figure nodes resolve components by name. A re-mention with no path of its own is
silent. This is a hard `FAIL` in both modes; the fix narrowed what it catches, not how
loudly it complains.

After the change, both measured repos pass — including under `--strict`.

### Changed — the generated page stops saying "clean" over findings it can see

`index.html`'s badge read the validator's exit code alone, which after the change
above would have printed **docs-check clean** over a document whose refs all resolve
to nothing. A page nobody wrote is believed precisely because nobody wrote it, so the
badge now counts both: failures keep the live orange dot, a run with notes and no
failures gets a static graphite dot and the count, and green is reserved for a run
that printed nothing at all.

### Documentation

STANDARD §7 now carries two tables instead of one, plus the names-vs-links rationale;
`docs-check` explains soft findings instead of listing only failures; `docs-sync` and
`docs-upgrade` say that a `NOTE [anchor]` still needs reading even when the exit code
is 0; the per-repo digest gains §8 with the same rule in Vietnamese. DESIGN-NOTES §2 is
re-reviewed as of this version and gains the limitation above.

## [0.27.2] — 2026-09-01

### Fixed — the 0.27.1 workflow carried the same check twice

The frontmatter gate was written wide first (it also flagged values opening with
`[` or `{`), then narrowed to the one rule that matters. The narrowing added the
new step without removing the old one, so 0.27.1 shipped both and the wide copy
failed on six templates using legitimate flow collections. Nothing outside
`.github/` differs from 0.27.1 — the plugin at both tags is byte-identical.

**The lesson is the round trip, not the duplicate.** Three CI cycles were spent
discovering things a local run would have shown, so the workflow's shell steps are
now extracted and run locally before a push. Seven of the twenty-eight fail on
macOS for reasons that are not defects — `sed -i` is GNU-only, and the tag gate
needs `GITHUB_REF_NAME` — which is worth knowing before reading a red line as a
finding.

## [0.27.1] — 2026-09-01

### Fixed — `skills/explain` loaded with no metadata at all

Its `description:` was unquoted and contained `four-gates standard: at least one
drawing`. YAML reads `": "` as a nested mapping, the whole block fails to parse,
and the skill loads with **empty metadata** — no name, no description, nothing to
trigger on. Present since 0.26.1 and invisible for four releases: the skill was
listed, was invocable by hand, and simply never fired on its own. `claude plugin
validate .` passes without `--strict`, which is how it survived local checks; the
0.27.0 tag run is where it finally went red.

`templates/docs/99_feedback/TEMPLATE.md` had the same class of defect from the
other direction: `{{PLACEHOLDER}}` is YAML flow-mapping syntax, so the template
itself did not parse even though every report generated from it did. Its
script-filled values are quoted now.

**A new gate, one rule wide.** Every frontmatter block in the repo is checked for
an unquoted value containing `": "` — stdlib only, no YAML dependency, and it goes
red on a mutation before it is trusted. A first version also flagged values opening
with `[` or `{`; those are legitimate flow collections (`components: []` ships in
six templates), and a gate with false positives gets switched off. One rule, and it
is the failure that actually happened.

`claude plugin validate . --strict` covers skills; this covers everything else that
carries frontmatter, which is where the templates live.

## [0.27.0] — 2026-09-01

### Added — `99_feedback/`, the folder for problems with the kit itself

Every folder under `docs/` described the product. None of them described **the
kit**, so a problem with docs-kit had nowhere to go: an agent that hit a wrong
`FAIL`, a hook that stayed silent, or a rule that could not be followed said so
once in a chat session, the session ended, and the report reached nobody. The next
repo hit the same thing. This is the only failure mode in the kit whose cost grows
with the number of repos using it.

`99_feedback/` is **core in every profile** — twelve core folders now, seventeen in
total — for the same reason `92_audit/` is: a repo with nowhere to record the
problem records nothing, and "we will remember to mention it" is the mechanism that
has already failed.

**One problem, one file, and the file is the prompt.** `docs_feedback.sh show <id>`
prints something that pastes into a docs-kit session as it stands — no summary
step, no re-entering the same facts into a tracker's fields. That is deliberately
the cheapest delivery available, because a report that costs a paragraph of
re-explaining is a report that does not get sent.

- **`scripts/docs_feedback.sh`** — `new <slug>` allocates the next `FEEDBACK-NNN`
  (read from `id:`, never from a filename — §3 has no exceptions) and stamps in the
  kit version, this repo's `owns` profile, the git rev, whether crew is stamped, and
  the platform. **Those are the fields a writer gets wrong**, and a problem that will
  not reproduce is nothing but its context — the same reason §6.1 prefers a commit
  trailer to a session's recollection. `list` is the dedupe check; `show` is "send
  it". Exit `3` on a repo scaffolded before the folder existed, naming
  `/docs-kit:docs-upgrade` rather than silently creating anything.
- **`TEMPLATE.md` is the single source of the form**, taken from the repo's copy when
  present and the kit's otherwise, so a team can adapt it without losing the command.
- **No field ends in `_ref`, deliberately.** A `*_ref` must resolve (§7), and a report
  has to outlive the ticket that surfaced it — including the case where that ticket is
  deleted. Ids get mentioned in the body as ordinary prose.
- **Validator and `INDEX.md` ignore the folder.** It records what the checks do not
  yet know how to catch; making it check itself would be a loop that answers nothing.

**Where the rule lives, so it fires without being asked.** STANDARD §12 defines the
four cases that qualify and the four that do not; §6 carries the trigger row; both
CLAUDE.md snippets carry one line each, which is what an agent actually has in
context. `docs-sync` gained Step 8 — one question at the end of a session, *did
anything here need a workaround*, filed while the command and its output are still
on screen. That placement is the point: the workaround was paid for an hour ago and
by the next session it is gone.

**The highest-signal case is a workaround already performed**, not an opinion about
friction. Hand-editing a generated file or skipping a gate is a cost that has been
paid, which needs no argument about whether it is real. `severity: silent` outranks
`blocks` for the reason §8 is built on: a gate that refuses is visible and gets
fixed, while a hook that stays quiet produces a session indistinguishable from a
clean one.

Reports stay after they are fixed, with `fixed_in:` naming the version. They then
answer the question a future reader actually asks — *why did this repo do that
strange thing for a while* — and one line of history costs less than the
investigation it replaces.

Crew gets EXECUTION §12 pointing at the same folder with `about: crew`. §5's pacing
and §6's merge procedure are calibrated on a handful of measurements from two days
in one repo (§11); the first thing that will be wrong about them is a threshold, and
the evidence for that is somebody quietly working around it.

Migration: existing repos run `/docs-kit:docs-upgrade`. Nothing else changes shape —
`--sync` adds the folder with its two seeds and touches nothing that is already there.

CI gained a step that files two reports, asserts the second gets `FEEDBACK-002`,
that no `{{placeholder}}` survives, that filed reports do not cost the repo a
validator `FAIL`, and that a pre-0.27.0 repo is refused with the upgrade path named.
The three folder-count assertions moved 16 → 17 and 11 → 12.

## [0.26.3] — 2026-09-01

### Fixed — the naming check was reading the wrong label

0.26.2 shipped `crew name` reading the CLI's session `name`. A session carries two
labels, set by two different gestures: renaming inside the desktop app writes the
TITLE only, `/rename` in a terminal writes both. Measured on four sessions renamed
in the app — each correctly named, each plainly readable in the sidebar — the check
came back red on all four. A check that fails on the exact gesture it asks for is a
check that gets switched off.

- It now reads the title: the last `{"type":"custom-title"}` record in the session
  transcript, reached from the sessionId in the live session entry. A session nobody
  retitled is reported as unnamed rather than compared against an empty string.
- **The grammar is project-first**, so any session list sorts by repo: a hat session
  is `<repo> · crew/<role>`, a ticket session `<repo> · b<nnn> · crew/executor` —
  keeping §1's token verbatim, and now zero-padded through the same `norm` the
  worktree and branch use (0.26.2 expected `b42` where `crew new 42` makes `b042`).
- **The mutual-exclusion claim is withdrawn.** 0.26.2 said the CLI refuses a name a
  live session holds. It does not: it hands out a different name and mentions the
  request was taken. Titles are not unique at all, so the rule makes a hat visible
  and nothing more — a human reading the list is what catches a duplicate. Corrected
  in EXECUTION.md, roles.md and steward.md.

### Fixed — four holes on the road from planner to a new executor session

All four came out of one real handoff, and none of them was the session misbehaving.

- **A whole Backlog item was spent archiving one Issue.** A ticket costs a worktree,
  a session and a merge — `crew new` prints the provisioning time, so the cost is on
  screen. Layer-2 bookkeeping is now explicitly not a ticket: whoever notices does it
  with the audit line. The boundary is code — one line of it is still a ticket, and a
  one-file ticket is `fast-pair`, not "not a ticket".
- **Nothing told the planner how to hand work over.** `planner.md` said "say: take
  BACKLOG-157", which only works when the receiver is already open. It now has the
  new-session case: the task title IS the session title, so it takes the executor
  grammar, and the prompt must stand alone.
- **The prompt used to point at a path.** `.claude/commands/executor.md` is not
  reachable from everywhere: the executor moves to a worktree at step 1, and a repo
  is free to gitignore `.claude/` — then the worktree has no copy at all. New
  subcommand **`crew role <role>`** prints the file from the MAIN tree, resolved
  through git. The shipped test builds a worktree that genuinely lacks the file,
  asserts that it lacks it, and then reads the role through the command anyway.
- **`executor.md` gained the same step 0 as steward** — `crew name executor <nnn>`
  before anything, including read-only work.

### Added — `crew-update`, the half that was missing

`crew-init` turns the layer on and its own guard turns an already-on repo away,
pointing at `docs-upgrade` — which only ever touched `docs/`. Between them a repo had
no route forward and sat on the version it was stamped with. Measured here: a repo
stamped at 0.26.0 while the installed plugin had been at 0.26.2 for two releases.

- **`/docs-kit:crew-update`** re-stamps and nothing else: no interview, no config
  write. It prints the version it is about to stamp first, because a session runs the
  plugin that was installed when it started, and stamping an old one quietly puts the
  old files back.
- **`crew_scaffold.sh` now writes what it wrote**: a sha256 per file at
  `.claude/crew/.stamp`. On a later run a file whose hash still matches is this
  script's own copy and is UPDATED in place; anything else is a human edit and lands
  as `.new` — which in `.claude/crew/` is usually the steward's own rule, the exact
  content that must not vanish under a kit update. Summary counts four classes now,
  and prints the `diff … && mv …` line for each file still needing hands.
- A repo with no manifest yet takes the conservative path once. That run writes the
  manifest, and every later update is automatic. No sha256 on PATH degrades to the
  old always-`.new` rule.
- `crew-init`'s guard, EXECUTION §9 and `setup.md` all repointed here.

### Changed — `explain` covers the repo's own machinery, and names its shapes

- **Scope**: it now triggers on a mechanism this repo runs on — a script, a hook, a
  skill, a command, a config key — alongside the Layer-2 ids. With it, a rule: open
  the file and say where you read it. Explaining a mechanism from memory is how one
  confident wrong sentence gets drawn four times, and this release contains that
  exact case (see the withdrawn claim above).
- **Three shapes**, chosen by the shape of the question rather than the topic:
  two columns for what-changed, one-source-to-many-outcomes for a branch, and
  stations stacked downward for what-happens-in-order. Four rules ride along —
  prose lives outside the picture, evidence is the real output, colour carries
  meaning and not sequence, one picture answers one question.

### Also

- README's command table lists `explain` and the three `crew-*` skills, which it has
  never done since the crew layer shipped.
- `scripts/crew_test.sh` is at **50 checks**, and the scaffold tests now run against a
  copy of the kit — a test that edits the checkout it runs from leaves the repo dirty
  the moment it fails.

## [0.26.2] — 2026-09-01

### Added — `crew name`, because a hat nobody can see gets worn twice

§1 has always given a ticket session a name (`<repo>/b157`), and the four hat
sessions had none — planner, tester, devops and steward all showed up in the session
list under whatever the CLI derived, so the one place a human can see which hats are
on showed nothing. The gap costs most at steward, where the rule is *only one of
these should exist*.

- **`crew name <role> [<nnn>]`** compares the running session against the naming
  grammar and exits 1 when it does not match. A hat session is `crew/<role> · <repo>`;
  a ticket session keeps the §1 token, `<repo>/b<nnn>`. Both grammars live in the
  script, so no role file spells either one out a second time.
- **The name is a readable fact, not an honour system.** The CLI writes
  `~/.claude/sessions/<pid>.json` with the session's `name`, and the pid holding it is
  an ancestor of the shell the check runs in — so the check walks up the process tree
  to its own entry. Verified against a live session before the rule was written.
- **A session cannot rename itself** (`/rename` is a CLI command, not a tool), so the
  failed check prints the exact line for the human and the role stops there.
  `steward.md` runs it as step 0, ahead of even read-only work.
- **The name doubles as mutual exclusion.** The CLI refuses a name a live session
  already holds, so a second steward on one repo collides at its first command instead
  of after both have edited the same rules file.
- **Fail open, as everywhere else in this kit** (§8): no session entry, or no python3,
  and the check reports the expected name instead of blocking the role.
  `CREW_SESSIONS_DIR` points the lookup at a fixture, which is how the shipped tests
  exercise the real process walk rather than a stub.

Only steward is held to the check today. The other three hats state their name and can
adopt it when someone measures a reason — same order as everything else here: evidence,
then warn, then block.

`scripts/crew_test.sh` is at **41 checks**, four of them new, known-bad case first.

## [0.26.1] — 2026-09-01

### Fixed — the explain skill could satisfy itself without drawing anything

`/docs-kit:explain` opens by declaring that bare prose does not pass, then shipped two
escape hatches back to prose and tables. A user who hit them read the result as the
skill ignoring its own headline rule, which is exactly what it was. Both hatches were
written as generosity toward a session with no drawing surface; in practice the session
is the one deciding whether a surface exists, and the cheaper branch wins that call.

- **The fast lane offered a choice.** "one table **or** one small diagram" meant three
  "no" answers to the lane questions bought a table and no picture at all. What shrinks
  in that lane is now the prose, never the drawing.
- **The deep lane published a floor made of tables.** "If none exists, two adjacent
  labelled tables are the floor" let a session declare, without checking anything, that
  no surface existed. A table is now a supplement; if every surface genuinely fails, the
  skill must name WHICH one failed and how, then draw the fallback in a fenced ASCII
  block.
- **One invariant now sits above both lanes**, so neither can be read alone: every run
  leaves at least one picture, and the lanes differ in how much you draw, never in
  whether you draw.

### Still unenforced, on purpose

The explain-gate hook from 0.26.0 fires only on `AskUserQuestion`, so an explanation
that closes with its level-2 check question written as text is never inspected — the
rule above is one the model follows, not one the harness checks. The hook and the skill
also disagree about what counts as drawing: the hook accepts only a `tool_use` on a
drawing tool, while the skill accepts a mermaid block in text. A `Stop`-time scan would
close both, and it waits for a release that can first measure how often such a scan
fires on a turn that did nothing wrong. §8's order is unchanged — evidence, then warn,
then block.

## [0.26.0] — 2026-09-01

### Added — the crew execution layer

docs-kit carried an idea from Issue to an approved Backlog item and stopped
there. What happens next — who takes the work, where, how seven parallel
sessions avoid each other, who merges — had no standard, and on a real repo
running 5–7 parallel Claude Code sessions for 3 days the gap had a price tag:
one owner request cut across 4 technical roles took **15h32** wall-clock with
**~87 minutes** of commits, and its longest stretch was **7h18 of finished
work sitting unmerged** — three times in two days. The first two tickets run
as *one ticket – one worktree – one session* closed in **15 and 41 minutes**.
This release standardises that layer. Every number below is a measurement from
that repo, kept on purpose: a rule without its number reads as an opinion.

- **`EXECUTION.md`** — a second source of truth beside STANDARD.md, governing
  how approved work runs: the Backlog item as the unit of work with one token
  reaching five places (`BACKLOG-157` → `../repo-b157` → `work/b157` →
  `repo/b157` → lock owner); three execution levels (`fast-pair`/`fast`/`full`)
  mapped onto the unchanged `lane` enum; five roles cut by request, not by
  technical layer, each with the constraint that earns its keep (a ticket
  graded LIGHT held the shared rig **871 s** — only a grader who is not the
  fixer ever hears that number; one manual pass playing the customer found
  **12 issues while the suite stayed green** — so the tester patches nothing
  and files Issues); named locks over shared rigs with a timestamped log; and
  pacing as three signals instead of a formula, because the origin repo's own
  `p` numbers (0.78, 0.36) came from ops-queue tickets that the model itself
  says must not set the executors' pace. A separate file on purpose: STANDARD
  declares its model fixed, the execution layer is still learning, and the two
  freeze at different speeds.
- **`templates/crew/`**, stamped by `/docs-kit:crew-init`: `scripts/crew`
  (`new` · `done` · `lock` · `status` — bash 3.2, config-driven, zero
  template substitution so `docs-upgrade` can re-stamp byte-identically), six
  role commands for `.claude/commands/` (each `disable-model-invocation:
  true`, so they sit in the user's `/` menu at zero model-context cost until
  typed — a role is a hat the human hands out, never one the model puts on
  itself), seven operating docs for `.claude/crew/`, and a CLAUDE.md snippet
  between `docs-kit:crew` markers.
  `crew new` refuses a ticket that is not in `docs/23_backlog/` — id
  allocation is read-then-write (§3), so a worktree allocating its own id
  collides deterministically; *no ticket, no tree* makes the collision
  impossible rather than unlikely. `crew done` is the merge procedure as a
  command, because a procedure kept as prose gets re-typed from memory and the
  two middle checks fall out first (the origin repo measured that failure
  class at **5 bites in one day**): merge dev into the ticket's tree, test the
  post-merge tree, check the main tree holds the dev branch, check it is clean
  (dirty files *named* — usually an open fast-pair edit), `--ff-only` with two
  retries when dev moves, then close through the `Closes:` trailer via
  `docs_close`, release the ticket's locks, remove the tree. Shared state
  lives in `../<repo>-crew/`, outside every checkout so all sessions see one
  lock table, resolved from `git worktree list` — computed, never guessed.
  And because a checkout is not a working environment, `crew new` provisions
  the tree from config — `copy` payload via APFS clonefile where the
  filesystem offers it (gigabytes in seconds), `link` for strictly read-only
  shares, `setup_cmd` for the rest — and logs the cost as a `SETUP` line,
  which is an input to grading: provisioning that dwarfs the ticket argues
  `fast-pair` or batching, and a ticket that *edits* a nested repo belongs to
  that repo's own crew. `crew done` force-cleans only leftovers crew itself
  put there; anything else uncommitted keeps the tree and gets named.
- **Two PreToolUse hooks under §8's warn-only doctrine**, silent without a
  `crew` key. The **explain-gate** (AskUserQuestion) reads the transcript as
  *events* and accepts a drawing-tool `tool_use` or the fast-lane marker in
  assistant-authored text since the last human turn. Its own messages never
  contain the literal marker: the origin repo's first gate string-matched the
  whole transcript, its refusal message contained both strings it hunted, and
  it blocked exactly once before holding the door open forever. Unreadable
  transcript → allow, plus a line in `gate.log`, so silence-from-broken never
  looks like silence-from-clean. Promotion to a real deny is per repo:
  `"crew": {"enforce": true}` — bought with evidence, not belief. The
  **resource-guard** (Bash) warns when a command matches a declared resource's
  patterns and nobody holds the lock; it stays warn-only permanently, because
  substring patterns measure the cooperative and miss the forgetful, and that
  ceiling is declared rather than papered over.
- **`scripts/crew_test.sh`** — 37 checks wired into CI. Every enforcement path
  is proven red on a known-bad case *first*, asserting the reason tag
  (`[gate:no-draw]`, `check 1`, `check 2`), never just the exit code; the
  suite includes the self-unlock regression (text that merely describes the
  marker must not open the gate) and survived a mutation run (breaking the
  marker regex turns exactly the lane case red). It also runs the CLI
  end-to-end on a scratch repo — `new` → trailer commit → `done` →
  `docs_close` flips the status citing the sha — and the scaffold's
  add-never-clobber policy.
- **Skills** `crew-init` (guards → detect-as-proposals → **role-readiness
  check**: a role with no evidence behind it — no test command, no prod
  branch, no deploy artifact — must be raised and asked about, never stamped
  silently; an absent role lands in `roles_absent`, its command file is
  skipped, and `crew status` keeps naming the gap → interview → config →
  stamp → snippet only by consent, per the §9.3 asymmetry), `crew-status`
  (a wrapper over `scripts/crew status` with docs-check discipline: relay,
  interpret, fix nothing), and **`explain`** — the four-gates method as a
  user-typed command (`/docs-kit:explain <topic>`): ground the topic via
  INDEX.md, pick depth with the three lane questions, BEFORE/AFTER drawing,
  two-sided trade-offs with numbers, ids as links, the two-measurement rule
  with its origin case, and one level-2 check question to close. It is
  model-invocable for one scope — explaining a layer-2 document or chain
  (Issue, Backlog, Proposal, Decision) — and waits to be typed for everything
  else; its `arguments:` field (the only frontmatter that holds the menu's
  instant submit) keeps a menu click from firing before the topic is entered,
  and `gates.md` slims to the law, pointing there for the method instead of
  duplicating it.

### Changed — the lane rule is three questions

STANDARD §5 gains: *is there an irreversible side effect — deleting data,
publishing outside the repo, a one-way flag, sending something to a person?*
It outranks the other two, because a rollback that takes 5 minutes restores
nothing that is already gone. Backward-safe: any yes only moves work *into*
the full lane, so no document that was valid before becomes invalid. All six
places that stated the two-question rule moved together — STANDARD §1 and §5,
the kit README, the scaffolded `docs/README.md` digest, the CLAUDE.md
snippet, `references/issue-capture.md`, and the brief skill.

Also: §6's Backlog-completed trigger names `crew done` for crew repos; §8
registers the two new hooks under its doctrine; §9.4 documents the `crew`
config key (absent = the layer is off — the same migration guarantee `owns`
gives); `hooks/hooks.json` adds the two PreToolUse entries.

### Deliberately absent, with reasons (EXECUTION §10)

No dashboard (a fifth status surface; `crew status` is the data source), no
`merge=union` (audit appends are serialized through `docs_close` on the main
tree), no crew-check skill (its two checks are deterministic and live inside
`crew status`), no validator enforcement of `scope_files:`/`execution:` (the
calibration log must first say what the thresholds should be — the split
threshold S > 6 rests on one data point), no brief integration yet (brief has
its own measured gates; it deserves its own release), and no Node: the origin
implementation was `.mjs`, and everything shipped here is bash 3.2 + python
3.9, the kit's own floor.

## [0.25.0] — 2026-08-31

### Changed — the Stop hook asks which document describes a file, not what the path looks like

Measured before anything was written, on this machine's own history. In
`savefee-be`, the Stop hook fired in **15 of 36 sessions**. The 57 distinct files it
named were **57 of 57 under `apps/api/`** — matched by the default `**/api/**`
pattern purely because the monorepo's service directory is called `api`. Fourteen
were test files, eight were markdown and changelogs. At most 17 were the schema or
route changes the rule was written for.

And in that repo the warning **could not be silenced by doing the right thing**: the
engagement check looked for `docs/22_decisions/` while the repo uses
`docs/20_decisions/`, and its Decisions are named `001_*.md` with no
`id: DECISION-NNN`. Editing code warned; opening a Decision to record it warned too.

*A directory called api* and *an API boundary* are not the same thing, and no glob
can tell them apart. So the hook stopped guessing from path shape and started asking
a question the documents already answer.

- **New `docs/MAP.tsv`**, written by `docs-render` beside `INDEX.md`: one line per
  path a layer 1 document claims — `path`, `doc`, `claim`, `verified_at`. Nothing
  new is authored for it. Every component already names its `path/in/repo` and every
  figure fence already takes a `code:` header; that relation simply had nowhere to
  live, existing only inside a validator run and vanishing when the process exited.
- **It carries no staleness verdict, deliberately.** Whether a claim has gone stale
  is a git question whose answer changes with every commit, while this file changes
  only when the markdown does. Baking the verdict in would make it wrong within a
  minute. `verified_at` is carried instead and readers run the comparison.
- **The hook reports by document, not by file.** A session that edits twenty files
  under one component now produces one line naming one document, instead of a list of
  twenty paths and no indication of what to do with them.
- **The engagement heuristic is gone.** "Any `ISSUE-NNN` mentioned anywhere in the
  transcript" is replaced by an exact test: a document the session also edited is not
  reported, because it was already being kept current. That is decidable, and it
  cannot be satisfied by accident or impossible to satisfy by naming convention.
- **Both hooks now require the repo to declare itself** — `.docs-kit.json` or
  `docs/22_decisions/`. Accepting a bare `docs/README.md` is what let the old hook
  run in a repo that uses a different folder scheme entirely and gets nothing from
  the model.
- `sensitive_paths` in `.docs-kit.json` is **no longer read**. Ignored, not rejected:
  an old config stays valid, it just no longer changes anything. Nothing replaces it —
  what it was tuning is now derived from the documents instead of declared beside them.

`--check` gates `MAP.tsv` exactly as it gates `INDEX.md`, and the reason is sharper:
a stale map does not produce a wrong warning, it produces a **missing** one, and a
quiet session looks exactly like a clean one.

### Fixed — `[anchor]` reported 8 false failures on a real repo, and 0 real ones

`lop-hoc-zalo` produced 8 `FAIL [anchor]` lines. Every one was wrong: all 12 paths
they named exist, and the glob among them matches 14 real files. The check that
exists to say "this document can no longer be verified" was saying it about
documents that were fine — which is how a check stops being read.

Two authoring forms the standard never forbade and the parser never accepted:

- **A comma-separated list in a `code:` header** — `code: app/page.tsx, lib/auth.ts`.
  `anchor_paths()` took the whole string as one path, so every multi-path header
  failed. A scenario rarely lives in one file, and one fence per file would split a
  flow that is genuinely one flow. Now split; `components` stays one path, because a
  component is one thing.
- **A glob** — `lib/validators/*.schema.ts` resolves if it matches at least one file.
  Fourteen sibling schemas are one fact about the codebase, not fourteen, and listing
  them all is a list that goes stale on the next file added.

`*` and `?` are the only metacharacters, and **`[` is not one**: `app/users/[id]/page.tsx`
is a real Next.js directory, and reading its name as a bracket expression would report
a file that is sitting right there as missing. Existence is tested **literally first**,
so any path that exists as written is settled before globbing is considered — which is
what makes the two rules coexist.

Against `git diff` a glob is compared by its longest literal directory prefix, since
no pattern will ever equal a filename git prints. Coarser than the glob, deliberately:
a `NOTE [stale]` that fires slightly too often costs one re-read, one that never fires
costs the whole check.

STANDARD §7 now defines what counts as one anchor, instead of leaving it to an example.

### Added — `Closes: BACKLOG-NNN`, and `docs_close.sh` for the half of docs-sync that was never a judgement

Two of `docs-sync`'s seven steps never needed a model, and both were being done by
re-reading a session's own history:

- **Step 2** asked which Backlog items the session finished, then wrote an audit line
  citing the session. The commit already knows. `Closes: BACKLOG-012` in the message
  is the author saying it, at the moment they said it, in something that outlives the
  chat — so the audit line now cites a **sha**, checkable years later by someone who
  was not there.
- **Step 6** asked what can leave the hot set. It is a pure predicate over
  frontmatter, including the Decision/Proposal chain, which is derived from which
  Backlog items cite the Decision in `source_ref`.

`scripts/docs_close.sh [--apply] [--archive]` does both and nothing else. It scans the
whole history every run rather than keeping state about where it stopped, which is safe
because the write is idempotent: a completion already recorded is skipped. First commit
per id wins — a later commit naming the same id is a follow-up fix, not a second
completion. A trailer naming an id no Backlog item has is **reported, never invented**.

It never writes into layer 1, never creates an Issue, and never writes an audit line
for work no commit claims. Those are judgements and they stay in the skill. Writing
the status and audit line by hand also stays entirely valid; the trailer is the
cheaper path, not a required one.

### Notes

- The sample gate held: `design/sample-*.html` are byte-identical across this change.
- CI gained four steps — `MAP.tsv` built from both anchor forms and gated, anchors
  accepting lists/globs/`[id]` segments while still catching a real miss, `Closes:`
  recorded once and inventing nothing, and the Stop hook staying silent in an
  undeclared repo and on unclaimed code while naming the document for claimed code.

## [0.24.0] — 2026-08-17

### Added — the ERD prints itself as DBML, for dbdiagram.io

Every ERD now ends with a collapsed **DBML** block. Copy it, paste it into
dbdiagram.io, and you get the drag-and-drop view with PNG/PDF export that the
static figure deliberately is not.

The whole design question here was *where the schema lives*, not how to print it.
Three tempting answers were rejected before this one:

1. **An `<iframe>` to a dbdiagram.io embed.** Five lines, and the schema stops
   living in the repo. A pull request that changes the data model would show an
   empty diff, offline readers get a white box, and print gets nothing.
2. **A `dbml` fence beside `erd`.** Cheap in code — `erd_figure` only wants the
   tuple `parse_erd` returns, so a second parser producing that tuple would inherit
   `svg_dag`, struct routing, crow's feet and the column table for free. Rejected
   anyway: two ways to write one fact in one folder, and the author has to choose.
   DBML also carries constructs with no home here — `Ref: a.id <> b.id` has no
   foreign-key column to leave from, `<` runs backwards, and `Enum`/`TableGroup`/
   indexes have no model at all.
3. **A converter script writing `schema.dbml`.** This one *looks* clean and is the
   actual trap: the moment the file is committed, somebody edits it instead of the
   fence, and the frozen copy is the one that goes stale — the same reasoning
   `.gitignore` already gives for `briefs/`.

What landed instead adds no file and no syntax. `erd_dbml()` reads the tuple
`parse_erd` already produced — never the fence text — and prints it beside the
figure and the column table. **Three renderings, one parse**, which is what the
column table has been since the ERD shipped. Cardinality stays underived-by-hand:
`>` is what a foreign key means, `-` when the key is `unique`.

**There is deliberately no reverse path.** Reading DBML back in is the same ~70
lines, and it is the one direction that would create a second place to author a
schema. One-way is a view; two-way is two sources.

Verified against `@dbml/core`, not by eye: the orderhub fixture parses to 5 tables
and 5 refs, and `refunds.order_id [unique]` comes back as `1 --- 1` while the other
four come back `1 --- *`. Where the figure has to compromise, the DBML does not —
`orders.parent_order_id` is nullable, but its `○` is lost to the converged trunk on
`orders.id` (majority wins, as designed), and the `[null]` flag survives in both the
column table and the DBML.

Sample gate held: `design/sample-current.html` gained exactly one `<details>` block
and all 12 SVGs are byte-identical to 0.23.0.

## [0.23.0] — 2026-08-11

### Added — item F: the docs tree follows what the repo actually owns

`docs/` has been 16 folders for every repo since the beginning. A library got a
`70_deploy/`; a backend got a `60_fe-integration/`. That invariant is gone, and this
entry is mostly about the four ways it could have gone wrong instead.

**One axis, not two.** The proposal called for `scope` (system/service/app/library)
beside `owns`. After item D landed — architecture already splits per service by
globbing the folder — `scope`'s only remaining job was "is this thing deployed?",
which is one token, not an enum. So `owns` gained a fifth token, `deploys`, and
`scope` was dropped before it existed. One declared field, one less thing to drift.

| `owns` token | folders it justifies |
|---|---|
| `endpoints` | `04_api/` |
| `screens` | `60_fe-integration/` |
| `deploys` | `40_services/` `50_runbooks/` `70_deploy/` |
| `data`, `jobs` | none — an ERD and a `[queue]` component both live in core folders |

The other eleven folders are core. A library scaffolds 11; a fullstack service still
scaffolds 16.

**The map lives in one file.** `scripts/docs_profile.sh` is sourced by both the
scaffold and the validator. "Which folders belong here" is one fact, and the kit does
not get to hold it in two places — the validator's own `owns` reader was deleted and
now calls the shared one.

### The four ways this could have gone wrong, and what stops each

1. **Every repo scaffolded by an older docs-kit changes shape.** It does not. An
   absent `owns` key means "nobody declared" and yields all 16, exactly as before.
   Nothing branches until somebody declares something. `"owns": []` is a different
   statement — a library that owns nothing conditional — and the reader distinguishes
   the two, which the 0.22.0 reader could not.
2. **A missing folder becomes ambiguous.** It is answerable: `.docs-kit.json` says.
   And because `owns` now decides folders, a typo in it costs a folder silently — so
   an unrecognised token is `FAIL [profile]` at both ends, refused by the scaffold
   before it writes anything and failed by the validator on a repo where it got in.
3. **`--sync` loses its definition.** It syncs toward the profile and still only
   adds. Declaring a new token and re-syncing is the whole upgrade path when a repo
   grows an API. The other direction does nothing: removing a token removes no
   folder and no file. Deleting documentation because a config line changed is not a
   trade anyone agreed to, and "extra folder" is a finding nowhere in this kit.
4. **The byte-identical sample gate covers one branch of four.** True — it renders
   one fixture, which takes one path. Every branch is asserted in CI instead: the
   exact folder set per profile, a clean validate with no layout NOTE, no seed file
   leaking in from an excluded folder, and the union of all profiles equalling the
   shipped template tree, so a folder no profile can produce cannot ship for nobody.

### The read model follows the profile

A page that nags about a section the repo deliberately does not have would undo the
whole point. `current.html` renders §4 API contracts only when `docs/04_api/` exists,
and `index.html` lists only layer-3 folders that are actually there.

**Section numbers are now assigned in render order** rather than written as literals,
so an omitted section closes the gap instead of leaving a hole. This also fixed two
cross-references that had been wrong since 0.20.0: inserting §4 shifted everything
after it, and the two prose lines pointing at "§4" and "§5" kept pointing one section
to the left of what they meant. Neither the sample gate nor any check could see it —
both branches rendered fine, they just said the wrong number.

### The detector proposes; only the user declares

`docs_detect.py` used to be forbidden from acting on what it knew. It now prints
`owns-hint:` lines — each carrying its evidence on the same line, `owns-hint:
endpoints — go.mod declares github.com/gin-gonic/gin` — plus `module-dir:` and
`module-count:`, the two-deployables fact it has always computed and never said.

It still writes nothing. `docs-init` shows the hints, asks with AskUserQuestion, and
scaffolds the answer. That asymmetry is what makes generous hinting safe: an
unconfirmed hint costs one option in a dialog, a silent one would put a wrong fact in
a file that decides the shape of the tree. Verified on five real repos — the Next.js
monorepo from 0.22.1 gets `data` (mongodb) and `screens` (next), which is exactly what
its architecture doc declares by hand.

### Fixed

- **`--sync` resurrected seeds somebody had deliberately deleted.** Deleting the
  example file once the real document is written is the documented thing to do, and
  the next sync brought it straight back — the rule was "copy any template file the
  repo lacks", and a deleted file is lacking. The rule is now **a seed arrives with
  its folder, never alone**: an existing folder is the repo's, and the only thing
  sync may put into one is nothing. A missing *folder* still returns with its seed.
  Found by running this release on a real Express repo, not by any test.
- **The design fixture never had an `04_api/`.** Shipped in 0.20.0, and every design
  sample since has shown "NO API CONTRACTS" — an empty state standing in for the
  section's real render. The byte-identical gate therefore covered neither the
  operations table nor the drift table, which is the whole of item H. The fixture now
  carries a contract with a matching `openapi.json`, so the samples show the state a
  healthy repo is in.
- `sensitive_paths`' fnmatch paragraph had drifted to the bottom of §9, under `owns`,
  where it read as a rule about profiles.

### What this does not claim

The measurable saving is close to zero. An empty folder costs no tokens: the renderer
skips it, `INDEX.md` has no line for it, no agent opens it. What F buys is a tree that
does not describe a repo the user does not have — a cognitive cost, not a token one.
Whether that was worth removing an invariant for is a question only real use answers,
and the honest position is that nobody has complained about empty folders yet.

## [0.22.1] — 2026-08-10

### Fixed — two things a real repo found that the fixture could not

Everything from 0.18.0 to 0.22.0 was tested against a fresh scaffold, the design
fixture, and CI mutations. Running it on a real Next.js repo — a monorepo with a web
app and a Zalo mini-app, 12 route handlers, MongoDB — found two defects immediately.
Both are false-positive classes, which is the failure mode that gets a warn-only check
switched off.

**`[id]` was not normalised.** Next.js and SvelteKit name route folders `[id]`, so
copying a route path into an `api` fence is the obvious thing to do. `norm_op` folded
`{id}` and `:id` but not `[id]`, and the contract went from clean to **four findings
caused by nothing but spelling**. It now folds all three.

**`NOTE [profile]` was looking at the wrong evidence.** The only signal wired was
"a folder holds documents", so a repo that obviously owned screens — it declared
`mini-app [ui]` right there in its architecture — produced no note at all. A
component's `[kind]` tag is far stronger evidence: it is the repo saying in its own
layer 1 what it holds, with a path to prove it. `[db]` now implies `data`, `[ui]`
implies `screens`, `[queue]` implies `jobs`, alongside the folder rule for `endpoints`.

### What the trial confirmed

Worth recording, because the point of the trial was to find out:

- Two architecture documents merged correctly, each component card naming its owner,
  and the cross-deployable edge (`mini-app -> api`, owned by the caller) rendered in
  the single graph. Item D holds on a real monorepo.
- `--check-api` matched **13 of 13** real operations against an OpenAPI spec generated
  from the actual route handlers, and caught the one endpoint planted to be missing.
  No false positives on a real API surface.
- `NOTE [stale]` fired on `web.md` alone when `lib/db.ts` was touched — the document
  that names the path — and stayed silent on `mini-app.md`. `FAIL [anchor]` caught a
  `git mv` of a real module.
- `docs_detect.py` read both manifests, including `mini-app/package.json` at depth 2.

One observation left unactioned: the detector sees two manifests and therefore knows
the repo has two deployables, but says nothing about it. That is the `scope` axis
sitting in data the detector already has, and it stays unused until F.

## [0.22.0] — 2026-08-10

### Added — `/docs-kit:docs-upgrade` and `docs_scaffold.sh --sync`

Everything shipped today changed what a scaffold contains — `_archive/` and `INDEX.md`
in 0.18.0, `04_api/` in 0.20.0 — and a repo scaffolded before them had no way to catch
up. `docs-init` refuses to touch an existing `docs/`, correctly, and its "add missing
pieces only" branch was **an instruction to an agent to run `cp -Rn` carefully**. A
careful file operation belongs in a script, not in a prompt.

`docs_scaffold.sh --sync` adds what is absent and never overwrites, edits, or deletes:
an existing file is the repo's content, and the script has no way to tell an edited
template from a deliberate rewrite, so it does not get to guess. Idempotent, and it
refuses a repo with no `docs/` rather than half-scaffolding one.

`/docs-kit:docs-upgrade` is the whole job around it — sync, regenerate the read models
(not optional: the sync may add documents, and a stale `INDEX.md` is worse than a
missing one), then re-run all three checks. It says out loud that **a newer standard
checks more than the old one did**, so `FAIL [anchor]` lines on an upgraded repo are
pre-existing drift being surfaced, not damage the upgrade caused. It changes no content
and routes every finding to whoever should fix it.

Six skills now; five still carry `disable-model-invocation: true`, so the always-on
context budget is unchanged — `brief` remains the only one Claude can reach on its own.

### Added — `owns` in `.docs-kit.json`, and the answer to "when does it get updated?"

Asking what a repo owns once at scaffold time would have been a mistake: that is state,
and state drifts. A backend grows a frontend; a service stops owning its tables.

So `owns` gets the treatment the kit already gives `verified_at` and `generated_from` —
**declare it, and let something deterministic notice when reality disagrees.** The
validator emits `NOTE [profile]` when a folder holds real documents that `owns` does not
account for. Optional throughout: a repo that omits it behaves exactly as before.

Two deliberate limits:

- **A file byte-identical to its shipped template is a seed, not content.** Without that
  rule the check fires on a fresh scaffold, because `04_api/example-api.md` ships with
  the plugin — and a warn-only rule that cries wolf on day one is a rule people switch
  off. Compared by bytes, not by name: `60_fe-integration/overview.md` has no "example"
  in its name.
- **Only the growth direction is checked.** `owns` claiming something the repo no longer
  has cannot be told apart from "nobody has written it yet". Guessing there would cry
  wolf, and the shrink direction runs into the unsolved deletion hole anyway.

Changing `owns` is a layer 1 change — what a repo owns is architecture — so it goes
through the Decision workflow, and `docs-upgrade` adds whatever folders the new `owns`
justifies.

This is the measurable half of item F. The breaking half — branching a fresh scaffold on
a detected profile — is deliberately still not done: the `scope`/`owns` axis was derived
from six repo shapes reasoned about, not six repos measured, and `NOTE [profile]` firing
(or not) on real repos is what turns that into evidence cheaply.

## [0.21.0] — 2026-08-10

### Added — `generated_from:`, the volatile half read instead of maintained

Item H, and it arrived much narrower than the proposal described it — deliberately.
The proposal imagined docs-kit *generating* the volatile half of a contract from route
tables. That was wrong: producing it means knowing the framework, Gin is not Express is
not FastAPI, and `docs_detect.py`'s whole discipline is to read declared facts rather
than infer them from a layout. **docs-kit consumes a standard artifact the repo already
produces. It does not generate one, and it should not.**

An `04_api/` doc may point `generated_from:` at `openapi.json` or a `*.proto`. The
renderer reads it at render time and prints the real operation list beside the
hand-written intent, marking each operation `matched`, `artifact only`, or
`documented only`. The sync cost of that half is zero, because nobody maintains it.

That is what makes the intent half worth a Decision gate: the part that changes often
stopped being a document.

### Added — `--check-api`: the enforcement §6 asked for and never had

§6 has always said a code change touching an API contract needs a Decision first.
Nothing could tell that the change had happened. Now something can:

```bash
docs_render.sh --check-api .     # 0 = match · 1 = drift, or the artifact is unreadable
```

Two findings, and they are not the same problem:

- **live but undocumented** — the §6 trigger firing after the fact. An endpoint shipped
  without going through the gate.
- **documented but absent** — the contract states something untrue.

An unreadable artifact fails too. A gate that quietly does not run is the failure this
gate exists to prevent — the same reasoning that made `INDEX.md` staleness a hard exit
in 0.18.1.

### Three constraints, each a consequence rather than a preference

- **OpenAPI must be JSON.** The floor is python 3.9 *stdlib*: it has a JSON parser and
  no YAML one. A hand-rolled YAML parser that misreads a contract is worse than one that
  refuses to read it, so a `.yaml` path fails with that sentence instead of a guess.
- **Events are excluded from the comparison.** OpenAPI describes no events, so counting
  an `event` line as missing would make the check cry wolf on every correct contract.
- **Path parameters are normalised** — `{id}` and `:id` are the same operation written
  by two tools, neither more correct — and `base` is stripped from both sides, so a spec
  that puts `/v1` in `servers` and one that puts it in every path describe the same API.

### Changed

- `generated_from` is an anchor, so `[anchor]` reports a moved artifact for free. No new
  check was needed; the mechanism added in 0.18.0 already covered it.
- `docs-check` runs all three read-only gates now — validator, `--check`, `--check-api`
  — and is explicit that these are more scripts, not more opinions.
- An unknown flag exits 2 instead of being silently treated as a repo path.

## [0.20.0] — 2026-08-10

### Added — `04_api/`, because §6 contradicted itself

Item E. The trigger table in §6 has always read *"code change touches a schema, **API
contract**, or component boundary → a Decision must already exist"*. The only place an
API contract could live was `60_fe-integration/` — layer 3, of which §4 says *"Edit it
directly. No traceability fields, no Decision needed."*

The standard demanded a Decision for a thing it gave nowhere to record. That is not a
gap in coverage, it is a contradiction, and it is why "thiết kế API thế nào" had no
answer in a model that otherwise specifies everything.

`04_api/` is layer 1: `service`, `protocol` (`http` | `grpc` | `graphql` | `event`),
optional `base`, plus the same `amended_by` / `rejected` / `verified_at` as Architecture.
Sixteen folders now, not fifteen. The PostToolUse hook guards it like the other two
layer-1 folders — otherwise the folder the Decision gate exists for would be the one
nothing watches.

**`service:` must name a component declared in `02_architecture/`.** That is the single
join between the folders and the validator enforces it under `[ref]`: a contract attached
to no service is worse than no contract, because the boundary then looks documented and
is not. Skipped while the architecture declares no components, so a fresh scaffold passes.

### Added — the ```` ```api ```` fence, and why it renders as a table

| line | meaning |
|---|---|
| `title:` `base:` `code:` | optional headers |
| `<VERB> <path>` | one operation |
| `event <name>` | an event this service publishes |
| `<- <Type>` · `-> <Type>` | what it accepts · what it returns |
| trailing ` — <gloss>` | explanation, the shared separator |

Every other fence draws because it carries a shape — a sequence, a lifecycle, a set of
relations. **A list of operations has none.** Drawing it would spend a figure number to
put boxes around a table, when §10's own rule is that the table carries the words. So
`api` is the first figure fence that renders as a table, and that is the design.

Unparseable input falls back to its source text, like every other fence: a contract
nobody can parse must never be displayed as one somebody can.

### The grammar is deliberately minimal, and that is the point

No status codes, no field types, no payload schemas. Those are the **volatile half** —
generated better than written, and stale within a sprint once hand-copied. Putting the
volatile half behind the Decision gate is exactly how a gate gets routed around, which
was the largest risk this item carried (recorded as limitation 3 in §9.2 of the
proposal).

What lives here is the half no generator can state: which operations exist at the
boundary, what each one means, and what the service deliberately does **not** expose.
That changes rarely, which is what makes it worth a Decision. The template ships
`## Không expose` and `## Compatibility` sections for exactly that content.

### Changed

- `current.html` gains §4 API contracts, right after Architecture; Business flows,
  Business logic and State machines shift to §5, §6, §7. The sidebar lists each
  contract by service.
- `INDEX.md` gains an `04_api` section — file, service, protocol, and the operation
  count, so an agent can tell whether a contract is worth opening.
- The lane test's first question widened from "does this modify the Architecture doc"
  to "does this modify a layer 1 doc — Architecture, Business logic, or an API contract".
  It always meant that; `04_api` made the omission visible.
- `docs-init` gained a step for writing contracts, `docs-sync`'s drift list gained the
  endpoint case, and both the digest and the CLAUDE.md snippet name the new folder.

## [0.19.0] — 2026-08-10

### Fixed — the renderer read one architecture document and silently dropped the rest

`02_architecture/` has always been a folder, and the validator has always globbed it.
The renderer opened `docs/02_architecture/architecture.md` and nothing else. So a repo
that split its architecture per service — the shape a monorepo of services actually
needs — had those documents **vanish from the sheet while `docs-check` called the tree
clean**. Rename the file and §3 rendered empty.

`build_current` now merges the folder: one component list, one data-flow graph, every
ERD and class block in document order, merged `tech_stack`, `constraints` and
`amended_by`. `main()` derives the component count and revision letters the same way.

Merging is not a compromise; it is what the ownership rule buys. A component belongs to
the document that declares it and an edge to the caller that declares it, so no fact is
written twice and re-assembling them reconstructs the system.

**With a single architecture document the output is byte-identical** — verified against
`design/sample-*.html` before and after the refactor.

### Added — item D of the cost proposal: one architecture document per service

STANDARD §4 now states the split and, more importantly, where each fact goes:

| Fact | Document |
|---|---|
| a component | the service that contains it |
| a table | the service that owns the writes |
| an edge `a -> b` | **`a`, the caller** — a dependency is a property of the thing that has it |
| the contract behind it | `b`, the callee |

Without that rule a split just duplicates: the edge `orders -> billing` looks like it
belongs to both. This is the same argument that makes ERD cardinality derived from `fk`
and a component card's `role` derived from `data_flow` — one source per fact.

The ERD was already following this by accident. A schema is only correct scoped to its
owner, and one fence holding every service's tables blows §10's 10-table budget while
saying nothing about who owns what. §10's wording moved from "the `02_architecture/`
doc" to "an `02_architecture/` doc" accordingly.

Each component card names the document that declares it (`owner`), and §3's source tag
reads `docs/02_architecture/ · N docs`. Both appear only when there is more than one
document, which is what keeps single-document output unchanged.

`docs-init` gained a step before it writes anything: decide how many architecture
documents this repo needs. `docs-sync`'s drift step gained the cross-document case — a
new service is a new document, and a new call between two services goes in the caller's.

### Added — `[ref]` now catches a component name declared twice

A component name **is** a reference key: `data_flow` edges name components and the
rendered cards resolve upstream/downstream by name. Two documents declaring `store` make
every edge touching it ambiguous, and the renderer resolves it by taking the first —
silently. It is now reported under `[ref]`, for the same reason a duplicate `id:` is.
The validator's `component_names()` mirrors the renderer's `parse_components()` so the
two agree on where a name ends.

### Fixed — an unrendered branch still referenced the old single-document variable

The "could not parse `data_flow`" fallback still read `arch_fm`, which the merge removed.
The design fixture parses cleanly, so that branch never runs there and the
byte-identical sample gate could not see it — a reminder that the gate proves the taken
path and nothing about the others. Found by rendering a tree with a deliberately
unparseable edge.

## [0.18.1] — 2026-08-10

### Added — `docs_render.sh --check`, the gate that makes the index safe to trust

0.18.0 made skills read `docs/INDEX.md` instead of globbing folders, and said in three
places that a stale index is worse than a missing one because the next agent trusts it.
It then shipped nothing that would notice. `docs-sync` was told to always re-render, but
anyone editing markdown and committing directly walked straight past that.

`--check` writes nothing, rebuilds the index in memory, and compares: `0` current, `1`
missing or stale, `2` no `docs/`. It goes through the same code path a real render uses,
so it cannot disagree with one — there is no second description of what the index should
contain. Only `INDEX.md` is checkable this way; the HTML pages embed a generated-at stamp
and a git ref and differ every run by design.

Wired into `/docs-kit:docs-check` as a second deterministic script — explicitly *not* a
second opinion; that skill's "report what the script said, add nothing, fix nothing" rule
is unchanged. Target repos get the one-liner in `docs/README.md` and the project README.

### Fixed — the wrapper swallowed the repo root whenever a flag came first

`docs_render.sh` forwarded only `"${1:-$(pwd)}"`, so `docs_render.sh --check <root>` checked
the *current* directory and reported on the wrong tree. It now forwards `"$@"`; the Python
side already defaulted to the current directory when given no root. Caught by the new CI
step on its first run, which is the argument for writing the test alongside the feature.

### Fixed — `docs-render` did not know `INDEX.md` exists

The skill that regenerates the read models reported three files and named only the HTML.
The script always wrote the fourth, so nothing was wrong on disk — but the skill would have
told the user the index was not part of what it just refreshed.

### Added — CI proves the gate works

A stale index must be caught, and `--check` must write nothing while catching it: the new
step renders, adds a document without re-rendering, asserts the check fails, and asserts
the checksums of every generated file are unchanged.

## [0.18.0] — 2026-08-10

### The model was optimising the cheap half of its own cost

Four questions started this: Issues/Backlog/Decisions pile up and burn tokens; the content
keeps getting longer; the things that actually matter (database, data paths, API, service
relationships) are never addressed concretely; and the scaffold should adapt to what kind of
product the repo holds. Splitting the lifetime cost of a docs set four ways — write, read,
verify, repair — showed the first two were being paid at the read step and the larger two
were not being addressed at all. This release lands the read-cost work and the first half of
the verify work. The rest is written up in [DESIGN-NOTES.md](DESIGN-NOTES.md), including a
self-assessment of what these changes still do not fix.

### Added — `docs/INDEX.md`, the read model for agents

The three HTML pages are the read model for people. Nothing was the read model for the
agent, so skills read whole folders: `brief` globbed all of `22_decisions/` to learn what was
settled, `docs-sync` globbed all of `23_backlog/`. That is one entire file per document, for
an answer whose size does not grow — while the folder's does, forever.

`docs_render.py` already parsed every one of those documents to build `changes.html`, so the
index costs nothing new to produce: one pipe-delimited line per document — id, status, refs,
file, description — grouped by folder, sorted, deterministic. Skills now read it and open only
the ids they need, and both skills say so as a rule rather than a suggestion.

The header is a fixed cost, so the saving is unremarkable on a fresh scaffold and large on a
real repo. That asymmetry is the point: the problem only exists at the second size.

**A stale index is worse than no index, because the next agent trusts it.** Regenerating is
therefore no longer optional in `docs-sync` — the step that used to say "skip silently if the
HTML views don't exist" now states that a skipped render leaves `INDEX.md` behind the
markdown, and says what skills must do until it is regenerated.

### Added — `_archive/`, so terminal documents leave the hot set

A Backlog item at `done` with its audit line written can never change again, but it kept
costing exactly as much to read as an open one. Each layer 2 folder may now hold an
`_archive/` subfolder for documents whose chain has completed.

The design had already cleared the way and never used it: §3 has always guaranteed that file
names are not reference keys, so moving a file breaks no reference. Use `git mv`.

**Archiving lowers read cost. It never lowers the standard.** The validator walks `_archive/`
exactly as it walks the folder above it, and CI proves it: a dangling ref inside `_archive/`
is still reported. Without that, "archive it" would become a way to launder a broken document.
Layer 1 is never archived — it is state, not history, and a component that no longer exists is
removed by a Decision.

### Added — `rejected:`, because layer 1 could not say what the system deliberately is not

`brief` was not being lazy when it read every Decision. A Decision with `outcome: rejected`
holds information that appears nowhere in layer 1: the architecture doc says what the system
*is*, never what was considered and dropped. So "read the index instead" would have been a
blind spot rather than a saving.

Architecture and Business logic now take an optional `rejected: []`, written by the same
Decision workflow that writes `amended_by`, and validated by the same rule — each entry must
cite an existing `DECISION-NNN`. With it, reading layer 1 alone is *correct*.

Both new fields are optional. A repo scaffolded before they existed stays valid; that is why
they arrived optional rather than required.

### Added — `[anchor]` and `NOTE [stale]`: the anchors that were already there

Every load-bearing fact in layer 1 has always carried an anchor into the source — a component
names its `` `path/in/repo` ``, every figure fence takes a `code:` header. **Nothing used
them.** `docs_validate.sh` checked that `components:` was *present*, never that anything it
named existed.

Two checks now do, and the split between them is deliberate:

- `FAIL [anchor]` — a named path no longer exists. Not a matter of opinion: the document
  cannot be verified against anything.
- `NOTE [stale]` — the doc carries `verified_at: <rev>` and some of the paths it names have
  changed since. Changed is not the same as wrong, so this warns, on the same reasoning as
  §8's warn-only hooks: blocking on a false positive teaches people to switch the check off.

The comparison is against the **working tree**, not HEAD. `docs-sync` runs before the session
is committed; comparing against HEAD would hide exactly the changes that session just made.

This is the mechanism by which docs become synchronised to a specific version, and it costs
zero tokens — a filesystem test and a `git diff`. It also bounds the expensive half:
`docs-sync` step 5 used to re-read Architecture in full every session and now reads code only
where these two lines point.

`[anchor]` does not make the validator check truth. It verifies that a named path exists,
never that the sentence about it is still correct — the most valuable sentence in layer 1
remains the one nothing can check.

### Fixed — the templates and the design fixture were both lying, and the new check said so

Turning `[anchor]` on failed a fresh scaffold immediately, which was the check working:

- `03_business-logic/business-logic.md` shipped `code: src/refund/approve.go` and
  `code: src/order/state.go`, files no scaffold creates. They are now `<placeholder>` values,
  consistent with the `erd` and `class` fences that always used them. Values containing `<` or
  `>` are skipped, which is what lets a fresh tree pass clean.
- `design/fixture/make-fixture.py` wrote `docs/` "and nothing else" while its architecture doc
  named five components and six `code:` paths — so the committed samples rendered a
  **`docs-check clean`** badge over a tree where ten anchors pointed at nothing. The fixture
  now writes the stub source tree those docs name. A design contract that displays a green
  badge for an unverifiable tree is worse than one that displays nothing.

Also fixed in passing: `design/sample-*.html` were stamped `render v0.15.0` while
`plugin.json` said `0.17.1`, so CI's "samples are reproducible" gate had been failing on main.
Regenerating for this release clears it.

### Changed

- `md_files()` reads a folder's `_archive/` subfolder too, and every loaded document carries
  an `archived` flag. Archived documents stay in the HTML and in `INDEX.md` (with an
  `_archive/` prefix on the file column) — hiding them would end a trace chain in an id the
  renderer cannot resolve.
- `load_docs()` gained an `architecture` key; the index needs it and nothing else changed.
- New `fm_list()` helper in the validator, shared by the amended-by and anchor checks, so the
  two cannot disagree about what a list entry is.
- `docs-init` step 3 now sets `verified_at` after reading the source, and `docs-sync` moves it
  forward only for documents it actually re-read.
- CI gained three mutation tests: a moved path must fail while placeholders stay silent, a
  dangling ref inside `_archive/` must still be reported, and `INDEX.md` must be byte-stable
  across two renders and contain every id in the tree.

## [0.17.1] — 2026-08-06

### Fixed — two sources of truth for one partition, and the executing copy was the unguarded one

0.17.0 told Step 6 to compose the workflow script "from this brief" — right in intent, too
loose in wording. Nothing stopped the composed script from arriving at a different split than
the ownership table in section 3, and when those disagree the copy that actually runs is the
script, not the table the user approved. That is the same defect this skill already refuses
elsewhere: a second copy of a decision is the copy that goes wrong, and the docs are the
source of truth.

Composing is now stated as translation, not a second design pass. The script derives its
partition from section 3 and never decides one; a script that wants a different split is
wrong, and a real disagreement is grounds to re-ask rather than to run the better-looking one.

## [0.17.0] — 2026-08-06

### Changed — the brief composes its own workflow instead of feeding a fixed one

0.16.0 shipped `workflows/brief-fanout.js`, a static orchestration script the skill called by
name. It is gone. The partition differs for every brief, so a fixed script could only ever be
a worse restatement of what the brief already says — and the brief says it well: sections 3,
4 and 6 carry scope, split strategy, shared files, the ceiling and the check, which is exactly
what a workflow script has to be written from. The brief **is** the input.

Step 6 now composes the script inline from the brief and runs it as a dynamic workflow, which
the user can watch with `/workflows`. The four properties that made the static script worth
having are stated as requirements on what gets composed: re-check the partition in code before
spawning anything (a prompt saying "do not collide" is a request; a partition rejected before
any agent starts is a fact), one agent per deliverable carrying its own exhaustive path list,
an independent verifier that reads files rather than the builder's report and fails closed,
and structured results naming every blocker, every shared-file need, and everything a cap
dropped.

## [0.16.0] — 2026-08-05

### Added — a brief can now say how the work splits, and run it that way

`skills/brief/SKILL.md` described work for exactly one receiving agent. Held against the
five things a usable orchestration input carries — scope, split strategy, verification,
output format, budget — it scored one met, two partial, two absent. Output format was its
strength. Scope bounded *authority* ("what may the agent not change") but never *paths*, and
could not express a read-only pass. Verification was the agent checking its own work. Split
strategy and budget were missing outright.

Four of the five are properties of *coordinating* work rather than of the work itself, which
is why a skill written for one agent never grew them — and why they now appear **only when
the work is actually being split**. A serial brief pays for none of it: path ownership and an
independent checker exist because two agents can collide, and one cannot. Phase 2 carries
them in existing sections: scope and split strategy as the `agent → deliverable → exact
writable paths` table in CONCRETE ASKS (with a read-only flag, so an inspect-first pass is
expressible at all), shared files and the agent ceiling in HARD CONSTRAINTS, the independent
checker in EXPECTED OUTPUT, and the blocked-agent rule in EDGE HANDLING.

The fifth is not conditional. `how to verify it` was too weak standing alone, so **every**
section 6 must now name what makes the result fail and must fail closed — a criterion nobody
could confirm is a failure, never a pass. That is a writing rule costing no dialog, because
acceptance criteria belong to the work; only *who runs the check* depends on how the work is
staffed.

The gate sits at the end of Phase 2, after CONCRETE ASKS is drafted — the first moment real
deliverables exist, so options are concrete partitions instead of the bare Yes/No the gate
rule forbids, and early enough that ownership boundaries still reach HARD CONSTRAINTS.
**Both dialogs propose rather than ask.** The skill has just written the brief and run the
disjointness test, so it already knows the paths and the counts; options lead with the
derived answer carrying real numbers, and AskUserQuestion's own free-text entry is what lets
the user override or extend it. Asking a user to *list* their write paths or acceptance
criteria is homework handed back — the same failure this skill exists to prevent, one level
up.

The skeleton stays at six sections — every piece has a home. The ownership table goes in
CONCRETE ASKS, the SHARED FILES list and the agent/spend ceiling in HARD CONSTRAINTS, the
blocked-agent rule in EDGE HANDLING, the independent check in EXPECTED OUTPUT.

Two rules exist because a split brief is read by a fleet rather than a reader. A ceiling is
**mandatory** in a split brief: without one nothing the brief says bounds how far the work
fans out. And section 5's escape hatch inverts — everywhere else it must name
AskUserQuestion, but a fanned-out agent has no such tool, so "end the turn" inside one means
it returns quietly while the others keep writing. In a split brief the agent records the
blocker and stops work on that deliverable instead.

**A size floor comes before the dialog.** Count the independent deliverables and the distinct
paths they write; below three deliverables or three paths the question is never asked and the
brief runs serially without comment. Fan-out costs a dialog, a partition to check, N agents
each re-reading the brief, a merge to supervise and a verification pass — under a small brief
that exceeds the wait it saves, and a dialog offered on a two-file change is how a user
learns to dismiss the dialog on the change that mattered. When the question *is* asked, the
counts go in the option labels, so the user answers from real numbers rather than a guess.

**A parallel answer then collects three parameters in one dialog and executes.** Mode
(inspect-first, where every agent reports what it *would* change and writes nothing — the
cheapest way to find a bad partition, since a wrong split costs a report instead of a merge),
ceiling, and whether each deliverable gets an independent verifier. A new workflow script
`workflows/brief-fanout.js` runs it, invoked as `docs-kit:brief-fanout`.

**The script re-checks the partition in code before spawning anything**, refusing on
overlapping paths, on a write into a shared file, and on a deliverable whose paths cannot be
enumerated. The duplication is the point: a prompt saying "do not collide" is a request, a
partition rejected before any agent starts is a fact. Three findings, each verified against
this repo rather than assumed, shaped the rest —

- **No agent gets an isolated worktree.** `briefs/` is gitignored with no tracked files
  (`git ls-files briefs/` returns 0), so a worktree starts without the directory and
  silently destroys the brief, reintroducing the exact defect 0.15.0 shipped to fix. Proven
  disjointness is what makes isolation unnecessary.
- **The caller pre-allocates every id as a literal.** `grep -rh '^id:' docs/` + 1 is
  read-then-write with no lock, and per-agent views of `docs/` make collision certain rather
  than likely — with the repair path closed by `references/issue-capture.md`'s own "never
  renumber an existing id".
- **A blocked agent records the blocker and stops that deliverable.** Fan-out agents have no
  AskUserQuestion, so "end the turn" inside one means it returns quietly while the others
  keep writing. The caller surfaces every blocker before merging, applies `sharedFileNeeds`
  serially itself, and runs the validator and renderer exactly once at the end.

Caps are never silent: the run reports what the ceiling dropped, what the guards rejected,
what failed verification, and any file written outside its ownership.

### Fixed — the gate with the most to settle was the one that broke

`skills/brief/SKILL.md` told itself two things that could not both be true. Step 2 of the
Phase 1 gate batches open decisions "up to 4 per call"; step 3 then said to *add one more
question to that same batch* in a `docs-kit` repo, for recording the Issue. AskUserQuestion
accepts at most 4 questions. So a gate that found 4 open decisions had 5 questions to ask,
and the file never reconciled it.

The consequence was not a dropped question. A 5th question makes the whole call invalid, and
a failed AskUserQuestion falls to step 4 — ask in plain text and end the turn. That is the
prose gate this skill spends five paragraphs forbidding, arriving precisely when the gate had
the most to settle. The Record question is also how consent to write into `docs/` is
collected, so losing the call loses the recording too.

Step 2 now says 4 is the tool's hard ceiling rather than a house style, and step 3 reserves
one of those slots instead of borrowing a fifth: at most 3 open decisions ride the first
call, and the rest go to the follow-up call step 2 already provided for. The reason is
written inline, per the skill's own technique (b) — without it, a future editor reads the
reserved slot as timidity and takes it back.

Found while analysing a proposed parallel-execution gate for the same skill; that analysis
shipped no behaviour change of its own.

## [0.15.0] — 2026-08-03

### Added — a brief now has a home, and the skill says what happens to it

`skills/brief/SKILL.md` used to end with one sentence about its own output:
*"Deliver the brief as a Markdown file the user can hand to the agent."* No path,
no owner, no lifecycle. In practice the file landed in whatever session scratchpad
the run happened to have, and stayed there. Seven of them had accumulated on the
author's machine — 136 KB filed across four different session ids under
`/private/tmp`, the oldest four days old — and a `grep` for cleanup logic across
`skills/`, `references/`, `hooks/`, `scripts/` and `STANDARD.md` returned exactly
one hit, which governs an abandoned Issue and not the brief file at all.

That is bad at both ends at once. The briefs accumulated, because nothing deletes
them; and they sat somewhere volatile, outside git and outside backup, filed under
an id nobody can read. The author had already worked around it by hand, keeping a
private `~/Projects/briefs/` the skill knew nothing about.

So the skill now states the contract it was missing. A brief goes to
`<repo-root>/briefs/` as `brief-<slug>.md`, and the full absolute path is printed
when the brief is handed over — a brief the user cannot find is a brief that was
not delivered. `briefs/` belongs in that repo's `.gitignore`, which makes adding
the line a write to a file the user owns, so it goes through AskUserQuestion like
every other such write; a repo with no `.gitignore` at all is a bigger act than
appending, and stops for a question of its own.

**`briefs/` is gitignored on purpose, and the reason is written into the skill so
nobody "fixes" it later.** A brief is the reasoning that led to a change, and this
file is where that reasoning belongs once the change lands. Commit both and the
repo carries two copies of the same decisions — and the brief, frozen at the
moment it was handed over, is the copy that goes stale.

**Nothing deletes a brief** — not the skill, not a hook, not `docs-sync`. The
temptation to add a sweep is exactly why the rule is stated rather than implied:
a brief records decisions that were already settled, so deleting it on a timer or
on "the work is done" throws away the *why* behind shipped code to reclaim a few
kilobytes. This is the same position Phase 1 already takes on an Issue left behind
by an abandoned gate.

`prompt-lessons.md` got the same treatment in passing. It was told to live *"in
the user's workspace"*, which is the identical defect seven lines further down;
it now sits in `briefs/` too, so one rule covers everything this skill writes.

## [0.14.1] — 2026-08-01

### Fixed — clicking `brief` in the menu no longer runs it with nothing to work on

`skills/brief/SKILL.md` now declares `argument-hint: "[what the work is about]"`
and `arguments: subject`. Both are needed, and they repair two different hosts.

In the terminal CLI, picking a command from the `/` menu writes `/name ` into the
input and then submits it, in the same breath — the only thing that holds the
submit back is the command declaring at least one named argument. `argument-hint`
does not qualify; it is display text. So a user who picked `brief` from the menu
intending to type a subject watched the turn start without one, and the skill fell
back to reading the subject out of whatever the conversation happened to contain.

The desktop app has no such brake. It runs the skill and injects an elicitation
block instead — `[Skill "brief" was invoked. It expects: …]` when the skill
declared a hint, and *"It did not declare an argument-hint, so infer what context
to collect from the SKILL.md instructions"* when it did not. The hint is the whole
difference between a turn that opens by asking and a turn that opens by guessing.

The other four skills are deliberately left alone. `docs-init`, `docs-check`,
`docs-render` and `docs-sync` genuinely take no arguments, so click-and-run is the
behaviour they want; giving them `arguments` would buy an extra keystroke and
nothing else.

### Changed — Phase 1's AskUserQuestion rule now says what it outranks

That same desktop elicitation block forbids AskUserQuestion and routes to the
`visualize` elicitation widget, which reads as a direct contradiction of Phase 1's
*"Resolve the gate with AskUserQuestion. Always."* The two govern different acts —
the host is collecting the **subject** before Phase 1 has anything to scan, while
the gate resolves **decisions** the conversation left open — and Phase 1 now says
so, along with why the obvious reconciliation is wrong: the widget is desktop-only,
and a gate that silently does nothing under the terminal CLI is worse than no gate.

### Removed — a helper pair that was never once called

`status_badge()` and `status_dot()` are gone from `scripts/docs_render.py`.
`git log -S'status_badge('` returns exactly one commit — 3550deb, the commit
that introduced `docs-render` — so the count went 0 → 1 and stopped there. The
one occurrence was the `def` line. It was never called, not even by the commit
that wrote it.

`status_dot()` did have a caller once, and lost it in 0.7.0. From then on the
two were a closed loop: `status_badge` was the only thing that called
`status_dot`, and nothing called `status_badge`.

The output was never wrong — `status_badge("docs-check clean", "live")` returns
byte-for-byte what the live code hand-writes. What replaced the pair is
`dot_html()`, and the reason is one line of vocabulary. `status_dot`'s sentinel
for *no modifier* is the empty string, so `status_dot("open")` emits a `d-open`
class that no rule styles — and `"open"` is a real state name in `ISSUE_DOTS`
and `BACKLOG_DOTS`. `status_badge` patched around that at the call boundary
(`if dot != "open"`), which is the special case leaking out of the function.
`dot_html` moved it inside. Every call site followed the one that spoke the
domain's own words.

`design/sample-*.html` are byte-identical after the deletion, which is the
proof the code was dead rather than merely unreachable-looking.

## [0.14.0] — 2026-08-01

### Added — `brief` became the forward path into Layer 2

STANDARD §6 has always said *"Starting work that is not in the Backlog → create
an Issue before writing code"*. Nothing implemented it. `docs-sync` only ever
built the chain backwards — its Issues carry the line "Created retroactively …
the work was done before this Issue existed" — and the Stop hook only nags once
the session is over. Layer 2 had a back door and no front door.

`brief` was already standing at the right moment: people run it immediately
before handing work off, which is exactly when §6 wants the Issue. It already
ran a decision-freeze gate that built a table of everything still open, and it
already read `docs/` — but only to *cite* decisions, never to *record* one.

So the front door is `brief` with the writing side switched on, gated on one
directory test (`docs/20_issues/`):

| Phase | New behaviour |
|---|---|
| 0 | Detect. No `docs/20_issues/` → the skill behaves exactly as before and writes nothing but the brief. |
| 1 | The gate's dialog carries one extra question: record this work as an Issue? Yes → the Issue opens at `status: exploring` holding the open-decision table — or straight at `open` when the gate found nothing worth asking about. |
| 1.5 | Gate closed → the Issue reaches `open`, then the lane test. Fast lane creates the Backlog item and promotes the Issue; full lane stops and asks. |
| 2 | Section 2 of the brief cites `BACKLOG-NNN` / `ISSUE-NNN` / `DECISION-NNN` instead of paraphrasing them. |

`exploring` is load-bearing rather than decorative: an Issue whose gate the user
walks away from stays there, which is exactly what STANDARD §4 reserves that
status for — "raw research, not yet a real Issue". Nothing cleans it up, and
nothing should.

Full lane **asks**, it never refuses — stop and draft the Proposal, or hand the
work over with a no-Decision-covers-this stamp in HARD CONSTRAINTS. Blocking is
how a plugin gets uninstalled, which costs every bit of enforcement it had; §8
already settled this for the hooks and the same reasoning governs the skill.

`brief` keeps its model invocability — it stays the one skill Claude may reach
for on its own — because the rule being enforced is "no unconfirmed writes into
`docs/`", not "no automatic invocation". The confirmation sits on the write.

### Added — `references/issue-capture.md`

Creating an Issue is now written once and read twice: by `brief` going forward
and by `docs-sync` going back. It is procedure only — `STANDARD.md` remains the
contract, and the file points at it rather than copying its tables, because two
copies of a contract drift and then neither is authoritative.

It also carries the rule that keeps the Stop hook honest: instructional text is
loaded into the transcript, and that hook treats a concrete id as proof the
session engaged with the docs workflow. A literal id with digits sitting in a
skill file silences it in every session, permanently. Prose says `ISSUE-NNN`;
digits live only under `docs/`.

### Changed — a relation is not a flow, and gets drawn like one now

`svg_dag` was built for ```` ```flow ````, where an edge means data moving. Four
figure types later it was still drawing every edge that way, including the two
where an edge means nothing of the sort. A foreign key does not travel and a UML
generalization does not travel, so a curve out of the middle of a box said the
wrong thing about them twice over: it started nowhere in particular, and the
middle of a tall entity box is a column that has nothing to do with the key being
drawn. Three foreign keys into `orders` all ended at `y=221`; the column they
actually name sat 33px away.

`route="struct"` swaps the curve for orthogonal lines with real anchors. It is
paint, not layout — layering, the feedback arc set and the return lanes are the
same code either way, so *one layered-graph engine* still holds.

| Relation | Leaves from | Lands on |
|---|---|---|
| `erd` foreign key | the fk column's own row | the row it names |
| `class` field of a declared type | that field's own row | the target's header band |
| `class` extends / implements | the header band — it belongs to the type, not to a member | the target's header band |

One relation is one line, from its own row to its own arrowhead, with a vertical
lane of its own in the column gap. Nothing is shared, so tracing a line backwards
can only end in one box. The one exception is measured rather than chosen: two
arrowheads fit in a 26px header band, three foreign keys into a 20px primary-key
column do not, so below that threshold they converge on a trunk with junction
dots — every tail still carrying its own marker on its own row. Where a converged
trunk's members disagree on a symbol, it wears the one most of them carry, and
the minority fact — a nullable key's `○` — is left to the `null` flag in the
table beside it.

Two coincidences that geometry alone would have shipped are now assertions. Two
relations leaving one header band no longer leave it at the same `y`, which used
to paint the dashed line over the solid one. And two feeders reaching a trunk
from opposite sides at the same `y` — a child's key and the parent's own key are
one coincidence apart — no longer draw a single unbroken line through the
junction that reads as "these two connect to each other".

A self-referencing key stops being a back-edge and enters its own box from the
side, which retires a 126px lobe below the rows and 15px of canvas.

### Changed — the ordering step Sugiyama has and this engine skipped

A column was ordered alphabetically: deterministic, and blind. It put
`SandboxAdapter` above `StripeAdapter`, so `extends BaseAdapter` had to climb
past everything the other one emitted, and no router could have helped — the fix
had to be the order. Each column is now ordered by the mean index of the nodes it
points at in the column to its right, sweeping right to left, ties keeping
alphabetical. Still reproducible byte for byte, still no iteration count to
converge. On the class figure it takes the best achievable crossings from 5 to 1.

This changes box order in existing figures, so it is the one change here that
`design/sample-*.html` could not absorb silently.

### Changed — arrowheads, and the constant that kept them off the box

Every marker in the renderer puts its tip on the path's own end point — the
chevron's point is at `viewBox x=8`, which is its `refX`; the triangle's apex at
12, which is its `refX`. `svg_dag` then ended every edge at `bx - 6`. So every
arrowhead in every figure stood 6px short of the thing it pointed at, while
back-edges below the rows already landed on the box. The rule that replaces the
constant: **an arrowhead's tip lands on the target's border.**

`markerUnits` defaults to `strokeWidth`, so a marker's real size is
`markerWidth ÷ viewBox × stroke-width`. Every flow arrowhead is `7 ÷ 10 × 1.6`;
the crow's foot and the UML triangle were written `12 ÷ 12 × 1.6`, 70% larger
than everything else on a 20px row pitch. Nobody chose that — it never got
compared. `MARKER_W` matches them by *ink* rather than by box, because the foot's
toes span 11 of its 12 viewBox units while the chevron spans 7 of 10. With a
19.2-unit foot the 6px gap read as part of the symbol; at 8.8 it read as a line
that stopped early. Shrinking the marker did not cause that defect, it exposed it.

### Changed — a flowchart says where it branches

Three shapes shared one 1.5px stroke on one white fill, so a chart that exists to
answer *where does this branch* gave the reader no way in. The diamond takes a
2px stroke and an `--l1-wash` fill and becomes the heaviest object on the page; a
step drops to 1.25px graphite and reads as ground; and the two ends stop being
identical capsules — the entry keeps full-weight ink, the exit is drawn light. No
new hue is spent: L1 was already the diamond's colour.

In the figure a class method is now `name(…)`. The full signature had been
printed once in the interface and once in every implementer — the same 46
characters six times — which drove each box to 467px and the canvas to 1012,
past `CONTENT_W`, so the right-hand column came out clipped. Fields keep their
types, and the signature keeps its own column in the table below.

### Changed — the tables under a figure

Six columns, horizontal rules only, the leading name repeated four to six times,
and about 40% of the cells an em-dash. Nothing held a column together for the
eye. Three devices, no row dropped — the table is still the figure's full
accessible reading: the repeated name becomes a band printed once; two vertical
hairlines cut each row into what it **is**, what it is **specified** as, and what
it **means**; an empty cell becomes a faint dot so it stops competing with real
text. `fk` moves back into the key column, where "what kind of key is this" is
actually answered.

A flowchart shipped two tables — a list of branch points and a list of edges —
and between them they never answered the question a reader arrives with: *at this
branch point, how many ways out, and where does each go.* They are now one
decision table, banded by source. A state machine is the same table with the same
shape: the band is the state and its meaning, the rows under it are the
transitions out of it, and a final state keeps its meaning with an explicit note
that it has none.

### Changed — the design contract caught up with the renderer

`design/design-system.html` stopped at v0.7.0, so the document that contracts
how figures look described none of the four figure types that arrived after it,
and two of its sentences had gone from stale to false — a scale rule splitting
graphs into `FIG 2a` / `2b` (deleted in 0.9.1, nothing replaced it) and column
order described as alphabetical. §6 now carries the four fences and what each
answers, the geometry a relation is drawn with, and what the table under a
figure is for. Its five figures are spliced from `design/sample-current.html`
rather than frozen in place, which is the actual fix for the drift: `FIG 2` had
been showing arrowheads standing 6px off their boxes underneath prose claiming
they land on the border.

Two mirror divergences surfaced while checking, both predating this work.
`.plot` had no `overflow-x`, so a figure wider than the column pushed the whole
page sideways instead of scrolling inside its own frame — the exact rule the
document states. `.lede` was 20px narrower there than in the renderer. A
scripted diff of the 157 shared selectors now reports no other difference.

### Fixed

- `README.md` described `/docs-kit:brief` as "Manual invocation only" and as
  writing no files. The second half is what this release changes; the first half
  had been stale since 0.9.0. `brief` really was manual-only back when it was
  `commands/brief.md`, which carried `disable-model-invocation: true`. Folding
  `commands/` into `skills/` dropped the flag and made `brief` the one
  model-reachable skill — the Invariants section was updated to say so, the
  usage table was not. Two descriptions of the same skill disagreed for a whole
  minor version.

## [0.13.0] — 2026-08-01

### Added — ```` ```class ````, the code's own contracts

The ERD says what the database holds. It says nothing about which type satisfies
which interface — and in a codebase whose architecture rests on "only
payment-adapter may call the PSP", that sentence is a claim about an interface
with more than one implementation, written down nowhere.

- **```` ```class ````** in the body of the `02_architecture/` doc, rendering in a
  new **Types & contracts** sub-section of §3 right after Data model. `class:` and
  `interface:` open a type; `extends` and `implements` are relation lines inside
  it; `+` and `-` mark visibility; a member containing `(` is a method and splits
  at the paren, not at whitespace — splitting on the first space yields the
  nonsense `Capture(orderID` / `string, cents int64) (Receipt, error)`.
- **Association is derived, never written.** A field whose type names another
  declared type draws its own edge, for the same reason `fk` draws an ERD
  relationship: one source per fact. `*`, `[]`, `...` and `map[…]` are stripped
  first, so `*http.Client` matches nothing — a type from another package is not in
  this picture. Method signatures are not scanned; one naming every type in the
  package would draw a graph nobody can read.
- **No composition, no aggregation.** The boundary between them generates more
  argument than insight, and hand-written it drifts from the code.

### Added — `scripts/docs_detect.py`, and `docs-init` uses it

Scaffolding a Go repo used to start from a blank `tech_stack:`. Now a read-only
detector reports what the manifests actually declare — language and version,
direct dependencies, docker-compose services and their images, which is where a
real `PostgreSQL 16` comes from, since no language manifest says it.

- It **writes nothing**. `docs-init` reads the report, asks, and writes — in the
  dialog Step 3 already had, because a trickle of dialogs is how a user stops
  reading them.
- **Only `tech_stack:` may be filled from it.** A manifest stating `go 1.22` is a
  fact; a component's description is a claim about behaviour, and STANDARD §4
  already calls `auth — handles auth` a failure.
- Every cap is printed. `dep:` stops at 15 per manifest and `dep-count:` states
  the true total, because a silent truncation reads as "that was all of them".
- `frontend: yes` is **reporting, not branching**. The tree is 15 folders for
  every repo; making it conditional would leave every backend repo printing a
  layout NOTE forever.

### Changed

- `svg_dag()` learned a `"sep"` row tag (a hairline above that row) and
  `entity_tag` (a stereotype inside the header band). A class box is the ERD's
  entity box with those two things — not a second kind of node — and neither
  changes any height.
- `implements` edges are **statically** dashed, graphite. Marching dashes already
  mean async or fast-lane, and a UML realization arrow is neither, so `svg_dag`
  gained an explicit `dashed` set rather than reusing the async flag.
- `docs-init` Step 3 now also asks for the ```` ```erd ````, ```` ```class ````,
  ```` ```flowchart ```` and ```` ```state ```` blocks. It had been telling agents
  to fill `components` and ```` ```flow ```` only — every fence added since 0.10.0
  was invisible to the one skill that populates a fresh repo.

## [0.12.0] — 2026-07-31

### Added — ```` ```erd ````, the data model

Architecture said what exists for services and what calls what. It said nothing
about the tables underneath, so the schema lived in a migration folder and in
whoever last read it.

- **```` ```erd ```` in the body of the `02_architecture/` doc**, rendered in a new
  **Data model** sub-section of §3 right after Components — because an ERD answers
  the question Components answers, one level down, for data instead of services.
  Read from that doc and no other: a data model filed under a product or a
  business rule is misfiled, and rendering it anyway would hide that.
- **`table:` opens an entity, one column per line**, flags in any order:
  `pk` · `fk -> t.c` · `unique` · `null`, plus the ` — gloss` every other fence
  already takes.
- **No relationship syntax, and no hand-written cardinality.** A foreign key *is*
  the relationship, and what it means is not a matter of opinion: many child rows
  point at one parent row. The child end takes a crow's foot, the parent end a
  single bar, `unique` makes the child end a bar too, `null` adds the empty ring.
  Writing that by hand would be a second source for one fact, and the picture
  would drift from the column list printed beneath it.
- A **self-referencing FK is an ordinary back-edge** on the return lanes from
  0.9.1. Nothing in this release routes an edge.
- `pk` / `fk` tags are graphite. They name no layer, so they buy no hue.

### Changed

- **`svg_dag()` now measures heights instead of multiplying by a row pitch.** An
  entity box is as tall as its table is long — the first node in the engine whose
  height is not `NODE_H`. Columns sum their members' heights plus a fixed
  `ROW_GAP`, vertical centring compares totals, and edge endpoints ask each node
  how tall it is. With every node one height the two forms are the same
  arithmetic, which is how the change was shipped as a proven no-op before any ERD
  code existed: the three existing figures re-rendered byte for byte.
- `svg_dag()` also gained `marks` (per-edge endpoint markers, either end allowed
  to be bare) and `defs` (raw `<defs>` from the caller). **It still does not know
  what a crow's foot is** — it places markers by id and `erd_figure` defines them.
  An edge with its own markers gets no gliding packet either: the packet means
  data moving, and a foreign key is a shape of the schema, not a flow.
- Figures on `current.html` renumber: the ERD is FIG 1, so the data-flow graph is
  now FIG 2. A consequence of where the section sits, not of anything else.

## [0.11.0] — 2026-07-31

### Added — ```` ```state ````, the entity lifecycle

0.10.0 gave branching rules a home. A rule tells you which way an order goes at a
decision; it does not tell you **where an order can be**. That list — `pending`,
`paid`, `shipped`, `refunded` — usually lives spread across an enum, a migration
and a handful of guard clauses, and nowhere written down whole.

- **```` ```state ````** in the body of any `03_business-logic/`, `01_products/`
  or `02_architecture/` doc. `initial:` and `final:` mark **real states** rather
  than adding `start` / `end` pseudo-nodes: a six-state machine has to show six
  boxes, and an `end` sink would need a fabricated edge out of every terminal
  state, inflating the figure and the transition table alike. States are rounded
  boxes; the start state takes a blue stroke; a final state takes a second border
  drawn **inside** the box, because an outer ring would push it past the column
  width every layout measurement is built on.
- **`state: <name> — <meaning>`, optional.** Declaring one state opts the file
  into a warning listing the ones still undeclared. It earns its place because a
  mistyped state reads as plausible — a stray box in a flowchart catches the eye,
  `shiped` sitting in a lifecycle does not.
- **§6 State machines on `current.html`**, its own rail station, and the
  transition table plus the state-meaning table under every machine.
- **No guard syntax.** A condition worth drawing deserves a ```` ```flowchart ````
  beside it, which is what §5 already is.

### Changed

- `svg_dag()` learned two shapes (`state`, `final`) and an `initial` argument.
  Loops came free: a retry, a return to the warehouse, a refund after delivery are
  ordinary back-edges on the return lanes built in 0.9.1 — a lifecycle is the
  cyclic case that machinery was written for.
- `seq_steps_table()` takes a `last_col` label instead of growing a second table
  function with identical columns. The `kind` column stays for state machines too:
  `~>` there means the move is made by a background job, not by the user.
- `decide:` and `state:` share one `split_decl()`, so the two cannot drift into
  two ideas of what separates a node name from the sentence explaining it.

## [0.10.0] — 2026-07-31

### Added — `03_business-logic/`, the fourth layer-1 folder

`data_flow` says what calls what. ```` ```flow ```` says what happens in what
order. Neither says **what happens when a condition holds** — a sequence has no
branches. That rule had nowhere to live, so it lived in people's heads.

- **`docs/03_business-logic/`** — layer 1, gated by the Decision workflow like
  Architecture, with its own two-field frontmatter (`domain`, `amended_by`). The
  scaffold is now **15 folders**. A repo scaffolded before this only sees an
  informational `NOTE [layout]`; nothing starts failing.
- **```` ```flowchart ````** — branch points declared with `decide: node — question?`,
  drawn as diamonds; steps in the edge grammar already used by `data_flow` and
  ```` ```flow ````; `start` / `end` as stadium terminals. There is deliberately no
  branch syntax: **a branch is an ordinary labelled edge**, so the layered engine
  places it by the same rule as every other label, and a retry loop is an ordinary
  back-edge on a return lane — both inherited from 0.9.1 rather than reimplemented.
  A branch label takes the diamond's own hue, spending no new one, because it is
  the most load-bearing text on the figure.
- **§5 Business logic on `current.html`**, its own rail station, and the numbered
  step table plus decide-question table under every chart.
- Decision tables stay **plain markdown tables**. A table is already a table; a
  grammar for it would have been a grammar for nothing.

### Changed

- `extract_flows()` → `extract_figures()`, a fence registry. Adding a figure type
  is now adding a name to `FIGURE_FENCES` plus its parser.
- The edge grammar moved into one `parse_edge_line()`, read by `data_flow`,
  ```` ```flow ```` and ```` ```flowchart ```` alike, so the three cannot drift into
  three dialects.
- `svg_dag()` gained a `shapes` argument and renders flowchart nodes through the
  same layering and back-edge routing as the data-flow graph — one engine, because
  two would mean maintaining that routing twice.

### Fixed

- **The architecture hook no longer fires on the plugin's own templates.**
  `templates/docs/02_architecture/` ends in the exact path the hook watches for,
  so anyone editing a shipped template got warned about a Decision that could not
  possibly exist — precisely the false-positive class that teaches people to
  disable a warn-only hook.

## [0.9.1] — 2026-07-31

### ⚠️ Removed — the matrix style is gone

`data_flow` had two presentations: a graph, and a source × target **matrix** for
flows that were dense *or cyclic*. The matrix is deleted. There is one style now,
and it is the graph.

The trigger, not the density, was the real problem. **A cycle sent any flow to the
matrix regardless of size** — a six-component API server with `cache -> api` and
`worker ~> api` was drawn as a 247×231 grid of nine dots, with every edge label
stripped off the figure and replaced by a marker meaning "look it up in the table
below". But request/response, callbacks, cache read-backs and retries are ordinary
shapes in a running system; treating them as an overflow condition punished the
common case.

The consolation the standard promised never arrived either. §10 said a matrix is
*"always accompanied by … a graph of each connected sub-flow that does fit"*, but
the code asked `len(group) < len(edges)` over **connected components** — and a real
system is connected, so there was exactly one group, the condition was never true,
and no sub-graph was ever drawn. What shipped was a bare matrix.

### Added

- **Back-edges.** Before layering, the renderer lifts out a *feedback arc set*
  (DFS from each root in name order; an edge into a node still on the stack is a
  back-edge), layers what remains, and draws the lifted edges back in on **return
  lanes below the rows** — narrowest run in the shallowest lane, so a short return
  nested inside a long one never has to cross it. A back-edge is told apart by its
  route alone: nothing else is drawn under the rows. That spends no new hue and
  keeps it distinct from the teal dashed async edges it may itself be one of.
  `a -> a` is a loop in its own lane. The caption states the count.
- The feedback arc set is not minimal (that is NP-hard) but it is **stable** —
  every iteration order in its computation is sorted, so the same input always
  lifts the same edges, and the rendered bytes stay reproducible.
- **The complete edge table is now printed under every flow figure**, not only
  under the ones that needed rescuing. The figure carries the shape, the table
  carries the words, and the table is the figure's accessible reading.

### Changed

- **The density budget stopped choosing a presentation and started choosing a
  warning.** With one style left there is nothing to switch to, so past the budget
  the graph is still drawn in full, at natural size, scrolling inside its own
  frame — with a note suggesting the flow be split across Architecture docs.
  Raised accordingly: **20 nodes · 32 edges · 10 per column** (was 12 · 18 · 7).
- `flow_groups()` was only ever called by the matrix branch and went with it.

## [0.9.0] — 2026-07-31

### ⚠️ Breaking — this plugin now installs switched off

`docs-kit` registers two hooks, `PostToolUse` and `Stop`. Hooks run without you
asking on that particular occasion, so the plugin ships `defaultEnabled: false`:
**a fresh `/plugin install` leaves it disabled** until you turn it on.

```
/plugin enable docs-kit@archi-ai-labs
```

Three things that are *not* affected:

- **Anyone already running `docs-kit`.** A choice recorded in `enabledPlugins`
  outranks this default, at every settings scope. Nothing flips.
- **The installer route.** `install.sh --plugins docs-kit` writes an explicit
  `true`, and naming the plugin is the decision this default was waiting for.
- **Claude Code before v2.1.154.** Those versions ignore the field and install
  the plugin enabled either way.

This is the judgement the marketplace installer has always made — with no
arguments it enables `trim-kit` only — moved into the plugin, where it also
covers people who never touch the installer.

### ⚠️ Changed — Claude reaches for one skill here, not four

Only `brief` stays model-invocable. `docs-init`, `docs-check`, `docs-sync` and
`docs-render` carry `disable-model-invocation: true`, which takes their
descriptions **out of context entirely** rather than merely locking the trigger.

What that costs: *"help me set up project docs"* no longer reaches `docs-init` on
its own. You type `/docs-kit:docs-init`. What it buys: the plugin's always-on
context cost is now **about 77 tokens**, one description, and the README states
that as a measured number.

`brief` was the one worth keeping open — someone assembling instructions for
another agent will not remember that a command exists for exactly that — and its
description is rewritten to name the situation rather than the feature, which is
what a description has to do to fire at all.

### Changed

- **`commands/` is gone; every command is a skill.** Three of its five files were
  six-line wrappers whose entire body said *"invoke the same-named skill"* — and a
  skill outranks a command of the same name, so **those three never ran**. They
  were dead files shaped like implementations. `brief` and `docs-render` held real
  content and moved to `skills/` with their history. The set of commands is
  unchanged: `brief`, `docs-check`, `docs-init`, `docs-render`, `docs-sync`.
- **Three descriptions stopped enforcing in prose what a flag enforces for free.**
  `docs-check`, `docs-init` and `docs-sync` each carried *"Use only when the user
  runs /docs-kit:…"* inside `description` — a sentence that rode in context on
  every turn to ask for the behaviour `disable-model-invocation` guarantees.
- **`plugin.json` carries the metadata a reviewer reads first** — `$schema`,
  `displayName`, `homepage`, `repository`, `license`, `author.url` — and CI runs
  `claude plugin validate --strict`.

### Fixed

- **`docs-sync`'s frontmatter would have shipped unparseable.** An unquoted
  `description` containing `: ` is a YAML mapping, not a string; the skill loads
  at runtime with **every frontmatter field silently dropped**. Caught by
  `claude plugin validate` before release, which is the argument for running it as
  a gate rather than a courtesy.

## [0.8.0] — 2026-07-31

### ⚠️ Breaking — the marketplace id changed

`docs-kit` moved to the `archi-ai-labs` organisation, and the catalog it ships in
moved into its own repo,
[`archi-ai-labs/agent-marketplace`](https://github.com/archi-ai-labs/agent-marketplace)
— it used to live at the root of `archimonde12/claude-trim-kit`, which meant the
marketplace was named after a person and hosted inside an unrelated plugin. The
marketplace is now called **`archi-ai-labs`**, so the install id is
**`docs-kit@archi-ai-labs`**. Existing installs do not migrate themselves —
remove the old one and install the new:

```
/plugin uninstall docs-kit@archimonde12
/plugin marketplace remove archimonde12
/plugin marketplace add archi-ai-labs/agent-marketplace
/plugin install docs-kit@archi-ai-labs
```

Or in one line from a terminal:

```bash
curl -fsSL https://archi-ai-labs.github.io/agent-marketplace/install.sh | bash -s -- --plugins docs-kit
```

`--plugins docs-kit` is required: the installer's default enables only
`trim-kit`, because `docs-kit` registers hooks and those are not switched on for
someone who did not ask.

### Changed

- **The README now follows
  [README-STANDARD](https://github.com/archi-ai-labs/agent-marketplace/blob/main/standards/README-STANDARD.md),**
  the frame every plugin in this marketplace shares. Four things were missing and
  are now present: a terminal install (Option 1) beside the in-Claude one, which
  the README previously had no way to offer; the installation appendix in full —
  how to read the script before running it, local dev, and the exact
  `extraKnownMarketplaces` / `enabledPlugins` JSON the installer writes; the
  manual uninstall route naming both of those keys and the `.bak` the installer
  leaves; and `/plugin marketplace remove` with its consequence stated. Nothing
  was removed — the model, generated views and enforcement sections stay as they
  were.
- **Project layout** now points at the real catalog repo instead of describing a
  marketplace hosted inside `claude-trim-kit`.

## [0.7.0] — 2026-07-31

### Added

- **A figure standard, written into STANDARD §10 and enforced in the renderer.**
  A figure is never scaled below its natural size — text shrunk to make a diagram
  fit is a diagram nobody reads. Figures wider than the column now scroll inside
  their own frame instead. The graph style has a published density budget
  (12 nodes · 18 edges · 7 per column; 8 lanes · 16 steps for sequences), and
  past it the renderer changes *style* rather than scale.
- **A second presentation style for dense flows: the matrix.** Over budget — or
  cyclic — `data_flow` renders as a source × target grid, which grows linearly
  where a graph's crossings grow quadratically, and which makes hubs visible as
  full rows. It ships with the complete edge table and with a graph of every
  connected sub-flow that does fit. A cyclic flow previously degraded to a
  bullet list; it now gets a real figure.
- **Business flows as sequence figures.** A ```` ```flow ```` fenced block in the
  *body* of any `01_products/` or `02_architecture/` doc renders as a sequence
  diagram — lifelines left to right, time down the page, participants ordered by
  first appearance, `a -> a` self-calls, async dashed teal, framed by optional
  `title:` / `trigger:` / `outcome:` / `code:` headers. They are collected into a
  new **Business flows** section on `current.html` rather than left buried in
  each card's collapsible. Deliberately a body fence and not frontmatter: the
  validator parses frontmatter with awk, and the flows belong next to the prose
  that explains them.
- **Component cards that say what a component is.** The entry grammar gains a
  backticked source path — ``name [kind] `path/in/repo` — what it does`` — and
  the card derives role, upstream and downstream from `data_flow` so nobody
  maintains a second copy. A `### <name>` section in the architecture body
  becomes that card's expandable detail.
- **docs-init Step 3 reads the repo's source** to fill components, data flow and
  business flows, with an explicit quality bar (`"auth — handles auth"` is called
  out as a failure). **docs-sync Step 5** compares the documented architecture
  against the code the session touched and opens an Issue on drift — it never
  rewrites layer 1 outside the Decision path.
- Open-source project scaffolding to match the house standard: `LICENSE` (MIT),
  this changelog, and `.github/workflows/validate.yml` — CI that checks the tag
  against `plugin.json`, lints the manifest, compiles the scripts on python 3.9
  (the portability floor), scaffolds and validates a fresh tree, asserts the
  validator still rejects a dangling ref, exercises both hooks, and fails if
  `design/sample-*.html` differ from a fresh render.

### Fixed

- **Roadmap bullets carrying an id lost their markdown.** One code path had three
  defects at once: the text was escaped rather than rendered, so `**WS3**` and
  `` `book` `` printed literally; ids were stripped with a bare regex that gutted
  a markdown link *and* its href, leaving `[](../21_proposals/-example.md)`; and
  refs were never deduped, so an id cited both as link text and inside the href
  produced two identical chips.
- **Edge labels could land on top of nodes.** Labels now live in the gap after
  their source column, and the gap is widened to hold them — overlap is
  structurally impossible rather than avoided by nudging. On a 13-node flow this
  took the count from 7 of 8 chips overlapping a node to zero. Labels over 17
  characters wrap onto two balanced lines to keep the gaps narrow.
- **A commented frontmatter field parsed as a string.** `parse_frontmatter` had
  no YAML inline-comment handling, so `components: []  # hint` — the exact form
  documented in STANDARD §4 — became a literal string, inventing a phantom
  component and a phantom flow edge on every fresh scaffold.
- **A ```` ```flow ```` example shown inside a ````` ````markdown ````` block was
  extracted as a real flow.** Fence scanning is now CommonMark-correct on fence
  length, so documentation about the syntax no longer renders as a diagram of
  placeholder text.

## [0.6.2] — 2026-07-31

### Changed

- **Product names are proper nouns.** The §1 sidebar read "Merchant Dashboard",
  "OrderHub API", "Đối soát giao dịch" — two English siblings and one Vietnamese
  one, which reads as a leak rather than a choice. The leak was in STANDARD §11,
  which classified `name:` as explanation and so had it translated; but `name:`
  is a nav target and a thing people say out loud, which puts it with the domain
  terms. §11 now states three rules instead: `name:` is a proper noun, names
  within one set keep one register, and the file name stays ASCII regardless.

## [0.6.1] — 2026-07-31

### Fixed

- **Translate the title, not the file name.** The v0.6.0 fixture filed a product
  under `đối-soát.md` to show that `slugify()` folds diacritics — demonstrating a
  case §11 forbids in the same release. The product keeps its Vietnamese title
  and moves to `reconciliation.md`; `slugify()` stays, reframed in its docstring
  as the safety net it actually is.

## [0.6.0] — 2026-07-31

### Changed

- **The language split reaches the templates and the fixture.** v0.5.0 translated
  the renderer's chrome but left every template in English, so a fresh scaffold
  handed the user Vietnamese explanations wrapped around English example content.
  All 14 templates, `docs/README.md`, the CLAUDE.md snippet and the orderhub
  fixture now follow STANDARD §11. Field names, enum values, id prefixes, roadmap
  column headings and `## Alternatives considered` stayed English — the renderer
  or the validator reads each of them literally.

### Fixed

- A regression from v0.5.0: `roadmap_kind()` turned a substring test into a prefix
  test, silently dropping the colour from roadmap columns whose heading did not
  start with the keyword.

## [0.5.0] — 2026-07-31

### Changed

- **Vietnamese explanations, English frame.** The generated views explained
  themselves in English while the docs they describe are written in Vietnamese.
  Structure stays English — folder and field names, enum values, id prefixes,
  domain terms, UI labels — and the 38 explanatory strings (ledes, notes, figure
  captions, empty-state hints) became Vietnamese. Written into STANDARD §11 so it
  is a contract rather than a habit.

### Fixed

- Two bugs that only Vietnamese input exposes, in anchor slugs and text measurement.

## [0.4.0] — 2026-07-31

### Added

- **Reproducible design samples.** `design/sample-*.html` are the shipped
  reference for what the renderer produces, but the recipe for regenerating them
  lived only in a scratch directory, so in practice they were unreproducible and
  drifted silently. `design/fixture/make-fixture.py` builds the fictional
  *orderhub* tree — which exercises every renderer branch — and
  `design/make-samples.sh` renders it and rewrites cross-page links so the three
  files browse as a set. Output is byte-stable: the fixture commit pins identity
  and dates, and `DOCS_KIT_NOW` pins the generation stamp.

### Changed

- **Colour became a budget, not decoration.** Four hue families spent by meaning:
  blue = Layer 1, violet = Layer 2, teal = the fast-lane bypass, orange =
  interactive or happening now. Green and red are stamped verdicts only; anything
  without a layer stays graphite; prose and tables never take a hue.

## [0.3.0] — 2026-07-31

### Added

- **Meaning-bearing motion in the diagrams** — pure CSS, zero JS. Exactly three
  animations: a white packet gliding along solid edges (data direction), marching
  dashes on dashed strokes (async / fast lane / amendment), and an LED pulse on
  live dots. No entrance or hover animation; `prefers-reduced-motion` disables all
  of it.

## [0.2.0] — 2026-07-31

### Added

- **`/docs-kit:docs-render`** — deterministic HTML views of `docs/`
  (`index.html`, `current.html`, `changes.html`), python 3.9 stdlib, no LLM and
  no network, styled per the "change-control print" design system. Same input
  docs produce the same output bytes.

## [0.1.0] — 2026-07-30

### Added

- Initial release: the three-layer docs model as an installable plugin —
  `docs-init`, `docs-sync`, `docs-check`, the `STANDARD.md` source of truth, the
  14-folder template tree, the deterministic validator, and two warn-only hooks.
- **`/docs-kit:brief`** — turns settled decisions into a delegation prompt for a
  coding agent, gating on a decision-freeze check first.

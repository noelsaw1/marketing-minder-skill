# RELAY · GH-17 Content Finder plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 2 / 3

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268):
     a beta test had this loop reach `Approved` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal `swept file: yes` or `swept file: no`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any `[Pass]` or "verified"/"confirmed" finding MUST
     carry a quoted span or a `file:line` citation — an uncited one is mechanically downgraded to
     `[Unverified — no citation]` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a `file:line` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat `[Pass]`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every `[Blocker]` or `[Should]` requesting a behaviour
     change MUST carry `Observed input:`, `Affected scope:` (the input predicate the change would govern),
     and `Falsifier:` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). `Observed input:` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     `fileA:line` vs `fileB:line` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop `file:line` trace plus an exact `Clone probe:` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is `[Should]`.
     A `[Blocker]` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays `[Should]`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     `Clone probe:` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + `Clone probe:` as `Declined — unproven generalization`.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including `Declined — unproven generalization` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + `Observed input:` / `Affected scope:` / `Falsifier:` / `Clone probe:`).
     For every Form 2 `Clone probe:` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     `[Unverified — clone probe failed/unavailable]` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → `Declined — falsified by clone probe: <cmd → exit + output>`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (`[Unverified — clone probe failed/unavailable]`, blocking
     `STATUS: Approved` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh-17-content-finder-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-17-content-finder-plan.md** — the read-only path that
  `relay-drive.sh --artifact-file /Users/noelsaw/Documents/GH Repos/marketing-minder-skill-gh17-content-finder-2026-12-02/docs/GH-17-content-finder-plan.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: producer
- Started: 2026-12-02
- Definition of Done: Read only the seeded plan first. Write 2–5 sentences under What this proposes and How the existing system works, per this document, plus What it's not when material. Record that input boundary before reading the README, Manager, Video Review, Raindrop and Weekly Plan documentation. Validate the proposed source/brand boundary, novelty and fallback, administrative write limits, and falsifiable acceptance criteria against those paths. Grade only this instructions-only scope with cited evidence and append a verdict.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

swept file: yes

Input boundary (recorded before consulting repository references): I read the entire seeded plan and the relay protocol. The initial paraphrase below uses the seeded plan alone.

#### What this proposes

Add a Content Finder skill to discover public sources and shortlist editorial ideas for a confirmed brand and public destination. Compare ideas with recent coverage by source and reader takeaway, label unverified leads, and include a next action for each idea.  [Unverified — no citation]

#### How the existing system works

As described by the plan, Marketing Manager uses a private brand file to identify the business and route requests. Video Review starts from a selected upload, Raindrop starts from saved bookmarks and controls its queue and CMS actions, and Weekly Plan schedules work.

#### What it's not

The plan limits delivery to skill instructions, routing, and documentation. It excludes a new script, backlog, or publisher and makes downstream handoff conditional on a request.

#### Findings

- [Pass] Public discovery has a distinct entry point. The plan adds one skill and discovery routes (`.relay-artifacts/GH-17-content-finder-plan.md:9–11`), alongside the README's module table and Manager routing list (`README.md:13–24`, `skills/marketing-manager/SKILL.md:119–131`). Video Review consumes an exact upload and its evidence (`skills/video-review/SKILL.md:8–13`), Raindrop consumes saved bookmarks with ID-first deduplication (`integrations/raindrop/SKILL.md:20–37`), and Weekly Plan owns calendar capacity and carryover (`skills/weekly-plan/SKILL.md:10–32`). Adding a route and handing off a selected topic on request preserves those entry points.
- [Should] Make the archive fallback and prior-coverage comparison falsifiable. **Observed input:** The mixed-mode case supplies a manufacturer sheet and a retitled mirror but supplies no prior destination article. The find-only case supplies a blocked source, expects zero verified findings, and supplies no usable independent source. Neither input drives the promised recent-coverage comparison or distinguishes an unavailable archive from an unavailable candidate source (`.relay-artifacts/GH-17-content-finder-plan.md:11,16–17`). Marketing Manager records unread pages explicitly, and Video Review limits partial findings to supported evidence (`skills/marketing-manager/SKILL.md:47`, `skills/video-review/SKILL.md:10–13`). **Affected scope:** Destination archives that contain prior coverage or are unavailable or incomplete. **Falsifier:** In the mixed-mode case, include one recent article with a different URL and title but the same takeaway, plus one supported idea with a materially different takeaway. Expect suppression or a repeat label for the first and retention of the second. With that archive blocked and the new source still usable, expect an attributed finding with novelty marked provisional and coverage disclosed. A repeat presented as new or a verified-source finding suppressed solely because the archive is unavailable fails.
- [Should] State the discovery write boundary and test the private-to-public data boundary in the same synthetic case. **Observed input:** The plan requires public-only outbound queries and requested handoffs, but its find-only acceptance case checks only a mismatched URL, a blocked source, and absence of publishing action. The only express CMS mutation limit appears in the implementation-verification bullet (`.relay-artifacts/GH-17-content-finder-plan.md:11,17–18`). Raindrop can write an unpublished CMS draft through an explicitly gated command, so checking for publication alone can pass even when a CMS write occurs (`integrations/raindrop/SKILL.md:14–18,108–138`). Manager requires a `Site:` identity match and acceptance before brand edits, and Video Review keeps private context local (`skills/marketing-manager/SKILL.md:12–18,103–107`, `skills/video-review/SKILL.md:10–12,15–20`). **Affected scope:** Discovery with private brand context, ambiguous destinations, or a requested handoff to a workflow with write capabilities. **Falsifier:** Use a synthetic brand with a unique private marker and a distinct public search term. Check proposed outbound calls for the public term and zero occurrences of the marker. Check that find-only produces zero brand, backlog, schedule, or CMS mutations, including unpublished draft creation, and that an explicit handoff carries a brief and leaves subsequent writes to the receiving workflow's existing authorization rules. State those limits in the plan's change paragraph.

#### Verification

- [Pass] The proposed unittest command matches the existing helper check (`README.md:116–118`). The frontmatter and route checks and the synthetic cases address different assertions (`.relay-artifacts/GH-17-content-finder-plan.md:15–18`). The cases above strengthen the proposed checks using synthetic inputs.
- Scoped file presence probe in this worktree: `test -f skills/content-finder/SKILL.md` → exit 1, `Content Finder file check exit: 1`. Each of `test -f skills/weekly-plan/SKILL.md`, `test -f skills/video-review/SKILL.md`, and `test -f integrations/raindrop/SKILL.md` → exit 0, matching the paths in `skills/marketing-manager/SKILL.md:129–131`.
- [Unverified — needs clone run] The artifact's named base revision, candidate implementation cases and post-change checks are outside this worktree's plan evidence. The CI and branch-protection statement is unverified here. The nearest Codebase Memory index was for a different checkout and revision, so the documentation evidence comes from the relay worktree's files.
- I swept all 18 lines of the seeded artifact and found no separate pre-existing defect relevant to this instructions-only scope.

VERDICT: FAIL

Basis: The routing and four-file change fit the documented workflows. The acceptance cases need a prior-coverage fixture and a blocked-archive fallback, plus observable checks for private query data and discovery-owned writes before plan approval.

Handoff: Producer, update the plan and record the disposition of both findings.

### Producer · Round 2

- [Should] Archive fallback and prior coverage — Accepted. The plan now requires a differently titled existing article with the same takeaway, a distinct angle that survives the filter, and an accessible original source with the archive blocked. Those cases have separate expected results.
- [Should] Discovery writes and privacy — Accepted. The plan now prohibits discovery-owned brand, backlog, schedule, and CMS writes, includes private and public query markers, and specifies a brief-only handoff subject to the receiving workflow's write rules.
- Added the operator's search scope from [the issue follow-up](https://github.com/noelsaw1/marketing-minder-skill/issues/17#issuecomment-7358141865). Review initial discovery and focused refinement via an available provider, exact-source verification of a creator's take, supporting authority, and insufficient-result handling against the updated plan. The operational envelope remains an instruction-only skill in the existing Suite.

Handoff to Reviewer for round 2.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->

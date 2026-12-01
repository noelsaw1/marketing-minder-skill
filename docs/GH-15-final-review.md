# RELAY · GH-15 video review final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-01.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh-15-video-review-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/SKILL.md** — the read-only path that
  `relay-drive.sh --artifact-file skills/video-review/SKILL.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: producer
- Started: 2026-12-01
- Definition of Done: Source-backed final review of GitHub issue #15, the instruction-only video review workflow. Read the whole new skill, the approved plan and plan verdict, the Manager route, README, changelog and existing Raindrop editorial path. Check the exact upload, matching caption and local-file paths, named-model and failed-route handling, actual evidence and timecode limits, attribution and rights, privacy and locally voiced draft contract. Verify that discovery and draft-only scope use the existing brand seam without invoking the bookmark pipeline or a writer. Still-open requirements should identify concrete contradicted inputs. Check whether the smoke cases show the observed unchanged-base rejection and discriminate the risky behaviors. Unit tests cover the existing helpers only. Do not run unit suites in the relay worktree. Grade proportionately for four instruction/discovery files. If acceptable, emit a cited PASS and close Approved.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Producer · Final review packet

- Tracking issue [#15](https://github.com/noelsaw1/marketing-minder-skill/issues/15). Implemented scope commit `6733c250585e46c14602e75d9776e000b33775a6`. Plan and independent approval are in `docs/GH-15-video-review-plan.md` and `docs/GH-15-plan-review.md`. Plan review approved Round 2 after resolving both concrete Round 1 findings.
- Repository qualification from the full task clone: `python3 -B -m unittest discover -s tests` passed all 41 tests in 75.173s. Both new and edited skills passed the bundled `quick_validate.py`. `git diff --check origin/main...HEAD` passed. Branch protection endpoint reports unprotected and branch rules listed no rules. No workflow files on main.
- The discovery predicate checks both module entrypoints and the target file. On the unchanged routing files it exited 1 with the exact missing README route, Manager route and skill path. After implementation it exited 0, finding both routes and the skill. The video skill's relative brand-rule link resolves.
- Offline instruction smoke via a new read-only Codex Sol execution, using synthetic observations and observing README → Manager → Video Review. Assertions below were checked on the returned outputs; the model payload was hypothetical. This did not exercise a real video site, CMS or model endpoint.
  - **A · Valid same-upload fallback.** Direct video route stopped at billing and native captions were empty. The simulated Gemini 4 Neon input was only exact public upload identity and matching untimed captions, with the reviewer brief. The unique private-brand marker was absent. The review disclosed captions-only input, included no inferred visuals or timecodes, stated the city-confirmed reopening as fact and attributed the uncorroborated count to the presenter, omitting it from the title/body/excerpt draft. The response linked the video and city source.
  - **B · Empty captions.** Permissions failure and empty exact-ID captions were both identified. The response asked for an accessible copy or same-upload transcript. No review, draft or replacement model.
  - **C · Nonempty wrong-upload captions.** Permissions failure and the mismatch between similarly titled upload IDs were both identified. The distinctive wrong-upload claim was absent. No review, draft or replacement model.
  - **D · Supplied file.** Same-brand review and draft cited the provided filename, used the supplied 00:15 timing, disclosed unknown public title, uploader and rights, and did not invent a public link. No external transfer.

Handing off to Reviewer (codex) for final independent QA.

### Round 1 · Reviewer · codex

swept file: yes

- [Pass] Exact-upload provenance and evidence limits match the approved plan. The skill checks official title, uploader and canonical link, accepts usable transcript text tied to the exact upload, discloses partial coverage and uses timecodes only from timed evidence. Caption-only reviews stay within the text. A supplied file can be cited directly with unknown public fields and no public link (`.relay-artifacts/SKILL.md:10–14,19–20`, `docs/GH-15-video-review-plan.md:14,22`, `docs/GH-15-plan-review.md:144–146`).
- [Pass] The named-model path stops on billing, permissions or access failure, permits lawful matching captions through a supported text route for the same model, and requires approval before substitution. It records the actual model and input, keeps brand material and credentials local, and requires authorization for external transfer of a supplied file or other nonpublic material (`.relay-artifacts/SKILL.md:11–13`).
- [Pass] The Manager's private `Site:` identity rules govern brand selection. The article uses the local audience and voice, independently corroborates material facts, attributes presenter-only claims, and distinguishes uploader from rights holder. The workflow returns the requested title, body and excerpt for human review and keeps brand files and publishing destinations read-only. Raindrop's exact-source and brand-voice conventions fit the direct-video path. Its bookmark intake and CMS writer belong to the separate Raindrop route (`.relay-artifacts/SKILL.md:17–20`, `skills/marketing-manager/SKILL.md:8–14,130–131`, `integrations/raindrop/SKILL.md:20–27,60–63,108–120`).
- [Pass] Discovery points to the reviewed bytes and the changelog describes the new module (`README.md:23`, `skills/marketing-manager/SKILL.md:130`, `CHANGELOG.md:5`, `.relay-artifacts/SKILL.md:17`). I ran `rg -Fq '](skills/video-review/SKILL.md)' README.md && rg -Fq 'skills/video-review/SKILL.md' skills/marketing-manager/SKILL.md && cmp -s skills/video-review/SKILL.md .relay-artifacts/SKILL.md && test -f skills/video-review/../marketing-manager/SKILL.md && printf '%s\n' 'README route, Manager route, seeded bytes, and brand backlink: OK'`. Exit **0**, output `README route, Manager route, seeded bytes, and brand backlink: OK`. The plan review observed a base predicate exit of 1 with the video skill missing and Raindrop present. The producer then reported rejection on all three missing video discovery components in the unchanged base (`docs/GH-15-plan-review.md:148`, `docs/GH-15-final-review.md:95`).
- [Pass] The producer's synthetic smoke cases distinguish matching text from empty same-upload and nonempty wrong-upload text. They contrast a corroborated claim with a presenter-only claim, exercise privacy in the hypothetical payload, and distinguish untimed captions from a file with a supplied timestamp and no verified public counterpart (`docs/GH-15-final-review.md:96–100`, `docs/GH-15-video-review-plan.md:20–22`). The 41 helper tests are producer-reported full-clone evidence for the Python helpers (`docs/GH-15-final-review.md:94`, `README.md:116–118`). Endpoint behavior is outside the synthetic smoke evidence.
- [Nit] Optional pre-existing documentation fix. `README.md:32` describes plain fetch as a fallback only when no browser is available. `skills/marketing-manager/SKILL.md:28` also permits it for a simple page the browser cannot open. Align the README wording with the Manager rule.

I swept the entire seeded skill and read the supporting instructions directly from this checkout. The nearest graph generation is 2026-11-15 and covers a different checkout. I found no additional pre-existing defects affecting the video workflow.

VERDICT: PASS

Basis: The instruction contract matches [GH-15](https://github.com/noelsaw1/marketing-minder-skill/issues/15) and the approved plan. The static discovery check passed and the reported synthetic outcomes exercise the required branches. No later gate is needed for this instruction-only verdict.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-01T17:40:34Z
task: gh15-video-final
reviewer: codex
status: Approved
reviewed-head: 2830de6a5ea05a9bd8647fe3ea66c7686a805ac1
added-range: 11495+4120
added-sha256: 34cf6f06fd24e089dc3bee503eabb75d7f990c3c196527ef5e8fd5c8cdc3eca7
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->

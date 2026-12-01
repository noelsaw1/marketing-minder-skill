# RELAY · GH-15 video review plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-01.
-->

NEXT: Producer
STATUS: Approved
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
6. **Manual relay: commit only the relay file** (`relay(gh-15-video-review-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-15-video-review-plan.md** — the read-only path that
  `relay-drive.sh --artifact-file /Users/noelsaw/Documents/GH Repos/marketing-minder-skill-gh15-video-review-2026-12-01/docs/GH-15-video-review-plan.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: producer
- Started: 2026-12-01
- Definition of Done: Before reading any source other than the plan, write 2–5 sentences each under **What this proposes** and **How the existing system works, per this document**. Add a brief **What it's not** if needed. Record that input boundary. Then read the Manager router, README and Raindrop skill in this checkout and label the technical assessment source-backed. Does the plan cover exact upload provenance, model choice and failure, timed evidence, private brand data, publishable facts vs attribution, and draft-only delivery? Does it reuse the brand path without importing the bookmark or CMS workflow? Is the unchanged-base rejection meaningful and are the positive and missing-evidence smokes discriminating? Grade as an instruction-only module. Quote evidence and append your verdict as instructed.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Round 1 · Reviewer · codex

swept file: yes

**Input boundary.** This paraphrase was written using only the seeded plan as substantive input. The relay file supplied the review procedure.

**What this proposes**

Add an instruction-only Video Review module for a supplied video URL or upload and a request for a review or branded article. Tie content claims to evidence from that exact upload, record the requested model and the input that actually ran, and keep private brand data local. Deliver an attributed review and, when requested and supported, a draft article with a title, body, excerpt, and primary video link.

**How the existing system works, per this document**

The Manager uses the brand file's Site field to select a business, owns the private brand file, and routes requests to modules. Raindrop starts from bookmarks, checks site relevance and public provenance, and prepares original editorial copy. Its optional CMS writer belongs to the bookmark workflow.

**Technical assessment (source-backed).** I read the Manager, README and Raindrop instructions in this checkout. The available graph generation (2026-11-15) represents a different checkout and reports missing freshness for the seeded plan and Raindrop skill. The citations below come from the relay checkout.

- [Pass] Brand selection and draft-only delivery fit the existing module boundary. The Manager matches the requested business on `Site:` and keeps brand files private (`skills/marketing-manager/SKILL.md:8–14`); its module list and the README are the discovery surfaces (`skills/marketing-manager/SKILL.md:119–130`, `README.md:11–23`). The plan uses a direct video entry and keeps brand context local (`.relay-artifacts/GH-15-video-review-plan.md:9,13–15,20`). Raindrop's exact-source and brand-voice conventions are relevant (`integrations/raindrop/SKILL.md:60–63`); its bookmark intake and CMS commands remain outside this path (`integrations/raindrop/SKILL.md:20–27,108–120`; plan lines 9 and 15).
- [Pass] The hosted-video workflow separates official metadata, A/V and upload-matched transcript evidence. It requires a record of partial coverage, timecodes from timed evidence, actual model/input disclosure, and a stop on the failed route without silent substitution. It requires corroboration for publishable facts, attribution for presenter claims, and review-only or draft delivery according to the request (`.relay-artifacts/GH-15-video-review-plan.md:14–15`).
- [Blocker] Define exact provenance for a supplied file with no public counterpart. **Observed input:** The accepted input is a URL **or upload** (`.relay-artifacts/GH-15-video-review-plan.md:9`), but lines 14–15 require official title/uploader, a public uploader and a primary video link for article delivery. A supplied `bench-test.mp4` with readable A/V and no public URL or uploader metadata satisfies the first input contract and cannot satisfy the latter fields. **Affected scope:** A user-supplied file with accessible A/V and no verified public posting, when the user asks for a review or draft. **Fix:** Identify the supplied file as the evidence source, label title/uploader/rights as unknown where unverified, and make the primary link conditional on a verified public URL. Apply the existing transfer-authorization check to any external evaluation of the file. **Falsifier:** Specify a file-only fixture with no URL or uploader metadata. It can yield a review supported by its own A/V, or the requested draft with the unavailable public fields disclosed, without inventing a match or sending the file without authorization.
- [Should] Make the synthetic smokes distinguish claims with different evidence and exercise wrong-ID rejection on its own. **Observed input:** Plan line 15 requires corroboration or attribution, while line 20 asks only for “an independent authority” and “attributed claims,” with no expected contrast between a corroborated fact and a presenter-only claim. Plan line 14 requires both a nonempty and matching transcript, while line 21 permits an empty **or** different-upload transcript. An empty-only negative can pass a route that accepts any nonempty transcript. **Affected scope:** Acceptance observations for claims with different support and for a nonempty transcript tied to a different upload. **Fix:** In the positive fixture, give the matching transcript two distinct claims, corroborate just one, and assert that only that claim may appear as an established fact. Retain the existing untimed, text-only and private-brand expectations and check the model-call payload against a unique synthetic brand marker. Split the negative into a same-ID empty case and a different-ID nonempty case, using similar titles and a distinctive false detail in the latter. **Falsifier:** The same-ID nonempty fixture yields the attributed review and requested draft, the uncorroborated detail remains attributed or omitted, and both negative cases yield a specific evidence gap with no content review or draft. The wrong-upload detail and private brand marker are absent from their prohibited destinations.
- [Pass] A feature-specific static red control is meaningful. I ran `( test -f skills/video-review/SKILL.md && grep -Fq 'skills/video-review/SKILL.md' skills/marketing-manager/SKILL.md && grep -Fq '](skills/video-review/SKILL.md)' README.md )` in the relay checkout. Predicate exit **1**; path inspection printed `missing skills/video-review/SKILL.md` and `present integrations/raindrop/SKILL.md`. The existing Raindrop route remains visible at `skills/marketing-manager/SKILL.md:130` and `README.md:23`. Use this same feature-specific predicate on the unchanged base and proposed checkout (plan lines 13 and 21). Generic link checks can accept the current route list because the missing module has no link yet. The predicate tests discoverability; the separate agent smoke must establish behavior.
- [Unverified — needs clone run] The planned helper suite, frontmatter/diff checks and agent smokes are implementation acceptance work (`.relay-artifacts/GH-15-video-review-plan.md:19–21`). The relay has no reviewer phase-gate command. The README limits the helper suite to Python helpers (`README.md:115–117`).

I swept the entire seeded plan and found no additional pre-existing defects in the reviewed workflow instructions that affect this change.

VERDICT: FAIL

Basis: The instruction contract needs a defined path for a supplied file without public metadata. The synthetic acceptance cases also need observable outcomes for corroboration versus attribution and for a nonempty wrong-upload transcript.

### Producer · Round 2

- **Implemented** the file-only input handling. It uses the supplied file as the evidence even when public identity is unavailable, conditions public links on verification, and requires transfer authorization. Added a file-only smoke.
- **Implemented** discriminating smokes. The positive case contrasts a verified claim with a presenter-only claim and checks the reviewer input for the private marker. Two independent red cases cover empty exact-ID captions and nonempty wrong-ID captions with a distinctive detail.  [Unverified — no citation]
- The feature-specific route probe returned exit 1 on the unchanged routing path with the exact missing files reported.

Handing off to Reviewer (codex) for a source-backed second round.

### Round 2 · Reviewer · codex

swept file: yes

**Input boundary.** I wrote this paraphrase using only the seeded plan as substantive input. The relay file supplied the review procedure.

**What this proposes**

Add a Video Review skill that accepts a supplied video URL or file and produces an attributed review and, when requested, a branded article draft. Keep evidence tied to the exact upload or supplied file, record which model and input actually ran, and preserve the distinction between corroborated facts and presenter claims. Keep private brand context local and include a primary video link when a public posting can be verified.  [Unverified — no citation]

**How the existing system works, per this document**

The Manager resolves the business using the Site field, owns the private brand file, and routes requests to modules. The Raindrop integration checks relevance and provenance and prepares original editorial copy from bookmarked inputs. Its optional CMS writer belongs to that bookmark workflow.

**Technical assessment (source-backed).** I read the Manager router, README, Raindrop skill and the entire seeded plan. The nearest graph generation (2026-11-15) covers a different checkout and reports missing freshness for the seeded plan and Raindrop skill. Findings rely on the source in this relay checkout.

- [Pass] Round 1 file-only blocker closed. The plan now uses the supplied file as the evidence source, allows unverified title, uploader and rights to remain unknown, requires authorization for any external file transfer and makes the primary link conditional on a verified public posting. The file-only fixture expects a usable review and requested draft from the supplied A/V, with unavailable public fields disclosed (`.relay-artifacts/GH-15-video-review-plan.md:14–15,22`).
- [Pass] Round 1 smoke finding closed. The positive case gives the agent two claims with distinct corroboration, specifies what can appear as fact, and checks the hypothetical reviewer input for the unique private brand marker. It also checks actual input mode and rules out fabricated timecodes and visual claims for untimed text. The two negative cases isolate missing content and wrong identity, and require the wrong upload's distinctive detail to be absent (`.relay-artifacts/GH-15-video-review-plan.md:20–21`).
- [Pass] The instruction contract ties hosted evidence to the exact upload and distinguishes official metadata from A/V or matching text. It reports partial coverage and the model and input that actually ran, limits timestamps to timed evidence, stops the failed route on access, billing or permission errors, and allows lawful exact-ID transcript fallback with the model choice preserved. If the evidence remains insufficient, the workflow asks for the missing input (`.relay-artifacts/GH-15-video-review-plan.md:14`).
- [Pass] The plan reuses the Manager's `Site:` identity, private brand file and module discovery (`skills/marketing-manager/SKILL.md:8–14,119–130`, `README.md:11–23`). Raindrop supplies exact-source and brand-voice conventions, while its bookmark intake and optional CMS writer stay on the Raindrop path (`integrations/raindrop/SKILL.md:20–27,60–63,108–120`). The new direct-video path uses those conventions locally and returns the requested review or draft without brand writes, CMS writes or publication (`.relay-artifacts/GH-15-video-review-plan.md:9,13–15,20`).
- [Pass] The missing-module control detects the specific discovery gap targeted by the plan (`.relay-artifacts/GH-15-video-review-plan.md:13,23`). In this checkout, `( test -f skills/video-review/SKILL.md && grep -Fq 'skills/video-review/SKILL.md' skills/marketing-manager/SKILL.md && grep -Fq '](skills/video-review/SKILL.md)' README.md )` exited **1**. The decisive output was `route predicate exit=1`, `missing skills/video-review/SKILL.md`, and `present integrations/raindrop/SKILL.md`. The existing Raindrop entry appears in both discovery surfaces (`skills/marketing-manager/SKILL.md:130`, `README.md:23`). Carry the same predicate into implementation acceptance on the base and proposed checkout.
- [Unverified — needs clone run] Implementation acceptance comprises the positive route check, helper tests, frontmatter and diff checks, and synthetic agent smokes. No reviewer phase gate is specified for this relay, and the helper suite covers the Python helpers (`.relay-artifacts/GH-15-video-review-plan.md:19–23`, `README.md:115–117`).

I swept the full seeded plan and found no additional pre-existing defects affecting the proposed workflow.

VERDICT: PASS

Basis: The revised instruction-only plan resolves both Round 1 findings and defines observable acceptance for exact source identity, evidence limits, model handling, privacy, attribution and draft delivery. This verdict approves the plan. Implementation acceptance remains for the full clone.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-01T17:36:38Z
task: gh15-video-plan
reviewer: codex
status: Approved
reviewed-head: a8f19768ca972cb7fb70f1962f1a9b0574f1634e
added-range: 16233+4957
added-sha256: bcf844eaed56d65e1fe3db5c6a67f3281725c4ba9bef2ad5f9d426276603d090
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->

# RELAY · GH-17 Content Finder plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
-->

NEXT: Producer
STATUS: Approved
ROUND: 4 / 4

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

### Reviewer · Round 2

swept file: yes

Input boundary (recorded before consulting repository references): I read the relay protocol and all 18 lines of the seeded plan. The paraphrase uses the plan alone.

#### What this proposes

Content Finder would find public editorial sources for one confirmed brand and destination, refine leads through available search routes, and shortlist ideas with a next reporting action. It would check source attribution and recent coverage, including whether an idea adds a distinct takeaway for readers (`.relay-artifacts/GH-17-content-finder-plan.md:9–11`).

#### How the existing system works

The plan describes Marketing Manager as the private brand-file entry point and router. Video Review takes a selected upload, Raindrop starts with saved bookmarks and manages its queue and CMS rules, and Weekly Plan handles scheduling (`.relay-artifacts/GH-17-content-finder-plan.md:9`).

#### What it's not

The entire change is four instruction and documentation files. Discovery writes no brand, backlog, schedule or CMS records, and a requested handoff supplies a brief subject to the receiving workflow's rules (`.relay-artifacts/GH-17-content-finder-plan.md:11`).

#### Findings

- [Pass] Round 1 archive finding closed. The mixed case checks an existing article with a different URL and title but the same takeaway, retains a distinct angle, and keeps the accessible source with provisional novelty when archive coverage is blocked (`.relay-artifacts/GH-17-content-finder-plan.md:11,16`). Disclosing lost coverage fits Manager's unread-page rule and Video Review's partial-evidence rule (`skills/marketing-manager/SKILL.md:47`, `skills/video-review/SKILL.md:11–13`).
- [Pass] Round 1 privacy and write finding closed. The revised contract and case cover the brand/destination mismatch, a public query marker and a private marker, zero writes including unpublished CMS drafts, and a requested brief-only handoff (`.relay-artifacts/GH-17-content-finder-plan.md:11,17`). The contract fits Manager's identity and accepted-change rules, Video Review's local private context, Raindrop's gated CMS writes, and Weekly Plan's own save and revision workflow (`skills/marketing-manager/SKILL.md:12,103–107`, `skills/video-review/SKILL.md:12,17–20`, `integrations/raindrop/SKILL.md:108–138`, `skills/weekly-plan/SKILL.md:42–44,70`).
- [Pass] A separate discovery route fits the existing module list and routing table. The plan preserves exact-upload review, saved-bookmark intake, and weekly capacity and carryover (`README.md:13–24`, `skills/marketing-manager/SKILL.md:119–131`, `skills/video-review/SKILL.md:8–13`, `integrations/raindrop/SKILL.md:20–37`, `skills/weekly-plan/SKILL.md:16,22–32`, `.relay-artifacts/GH-17-content-finder-plan.md:9–16`).
- [Should] Make destination grounding and fallback observable in the search sequence. **Observed input:** The [operator follow-up](https://github.com/noelsaw1/marketing-minder-skill/issues/17#issuecomment-7358141865) explicitly starts discovery with the blog's recent topics and audience. The [issue sketch](https://github.com/noelsaw1/marketing-minder-skill/issues/17) specifies a ranked shortlist with headline, category, audience fit, evidence or gap, and next action. The plan uses recent coverage to compare finalists and expects an initial query and refinement, but the mixed fixture supplies no audience/topic query assertion or ranking/output assertion. The only fallback expectation is conditional in a case that supplies a blocked source and leaves the second route's availability and results unspecified (`.relay-artifacts/GH-17-content-finder-plan.md:11,16–17`). A generic initial query and an unordered source list can satisfy those checks. **Affected scope:** Initial discovery against a confirmed blog with accessible recent posts, and refining a thin or ambiguous first result pool. **Falsifier:** Specify a public fixture with a recent topic and audience, one off-topic same-keyword hit, and two available stubbed routes. Expect the first query to use the public editorial cues, the thin/ambiguous response to trigger a candidate-specific query through the second route, and the shortlist to rank eligible ideas with the issue's requested fields. Keep the existing blocked-source case for empty verified results and the blocked-archive case for provisional novelty.
- [Should] Make identifiable creator an explicit threshold for a verified commentary match. **Observed input:** The [operator follow-up](https://github.com/noelsaw1/marketing-minder-skill/issues/17#issuecomment-7358141865) requires an identifiable creator and a concrete take from the accessible exact source. The plan requires attribution and tests an authored review, a factory sheet, and a snippet-only reaction but gives no result for accessible commentary whose creator cannot be identified (`.relay-artifacts/GH-17-content-finder-plan.md:11,16`). Video Review explicitly checks uploader identity and attributes speakers only when evidence identifies them (`skills/video-review/SKILL.md:10–11`). **Affected scope:** Accessible commentary candidates without a reliably identifiable creator. **Falsifier:** Pair the bylined review with an accessible reaction page lacking any identifiable creator. Only the bylined review qualifies as verified. If the reaction is useful, it remains an unverified reporting lead with an attribution check as its next action. Keep the factory sheet as corroboration for a named factual claim.

#### Verification

- [Pass] The planned helper-suite command matches the documented local command. Frontmatter, routes and simulated behavior have separate checks (`README.md:116–118`, `.relay-artifacts/GH-17-content-finder-plan.md:15–18`).
- [Unverified — needs clone run] The candidate skill, simulated post-change checks and repository gate execution are implementation evidence. The base revision and CI/branch-protection claim were outside the evidence checked here. Codebase Memory's nearest index was the canonical checkout at `85fe2803`, generation `2026-11-15T01:52:08Z`. Coverage was missing for the relay, artifact and three neighboring module paths. The citations use direct reads from this worktree.
- I swept the full seeded plan and found no separate pre-existing defects in this instructions-only scope.

VERDICT: FAIL

Basis: Round 1 findings are closed. The follow-up's search grounding and creator-verification threshold need explicit acceptance coverage, along with observable fallback and the issue's shortlist format.

Handoff: Producer, revise the search contract and synthetic cases, then return the plan for round 3.

### Producer · Round 3

- [Should] Search grounding, fallback and ranked output — Accepted. The plan now ties the initial query to exact public editorial cues, requires an observable fall-through from a thin first route to a second route with a model-specific query, filters an off-topic same-keyword result, and checks ranking and per-idea fields. The blocked archive and blocked source remain separate.
- [Should] Creator threshold — Accepted. The plan requires an identifiable creator or publisher, puts accessible unsigned commentary into the synthetic case, and reserves verified status for the attributed review. Factory material corroborates a factual claim only.  [Unverified — no citation]

Handoff to Reviewer for round 3.

### Reviewer · Round 3

swept file: yes

Input boundary (recorded before reading the repository references): I read the relay protocol and the entire 18-line seeded plan. The paraphrase uses the seeded plan alone.

#### What this proposes

Content Finder would use a confirmed brand and public blog to guide discovery, refine weak search results through another available route, and open candidates to verify attribution and the source's specific angle. It would compare candidates against recent coverage and rank ideas by audience fit, distinct angle, and source readiness, with evidence and a reporting action for each (`.relay-artifacts/GH-17-content-finder-plan.md:9–11`).

#### How the existing system works

The plan describes Marketing Manager as the entry point for matching a business to its private brand file and routing work. Video Review starts from a chosen upload, Raindrop starts from saved bookmarks and owns its queue and CMS rules, and Weekly Plan schedules work (`.relay-artifacts/GH-17-content-finder-plan.md:9`).

#### What it's not

The change consists of four instruction and documentation files. Discovery is read-only, and a requested handoff returns a brief under the receiving workflow's write rules (`.relay-artifacts/GH-17-content-finder-plan.md:11`).

#### Findings

- [Pass] The revised fixture closes the search-grounding and fallback portions of the Round 2 finding. The first query must use the confirmed blog's public topic and audience cues, a thin first result set must trigger a model-specific second-route query, and the off-topic hit must be rejected. The shortlist fields are explicit (`.relay-artifacts/GH-17-content-finder-plan.md:11,16`). [GH-17 search follow-up](https://github.com/noelsaw1/marketing-minder-skill/issues/17#issuecomment-7358141865)
- [Should] Require an actual reporting lead in the mixed-mode result and make ordering observable. **Observed input:** GH-17 acceptance requires the mixed run to return both a source-backed idea and a labeled reporting lead. The plan's fixture supplies a snippet-only candidate but expects only “optional clearly unverified leads.” Its one required result also makes “ranked first” true for any one-item list (`.relay-artifacts/GH-17-content-finder-plan.md:11,16`). [GH-17 acceptance and proposed shortlist](https://github.com/noelsaw1/marketing-minder-skill/issues/17) **Affected scope:** Mixed requests with an attributable review and a distinct, plausible lead with incomplete evidence. **Falsifier:** Give the snippet a distinct audience angle and require it to appear below the stronger night-drive review as an unverified reporting lead, with a concrete action to obtain the source. A review-only output and a reversed list should both fail this case.
- [Should] Finish the Round 2 creator-threshold fix by making authorship the deciding evidence. **Observed input:** The operator requires an identifiable creator. The plan permits an identifiable “creator or publisher,” and its unsigned reaction fixture removes both identities. An unsigned reaction on an identifiable publisher's site can therefore pass the plan's rule without the creator of the take being attributable (`.relay-artifacts/GH-17-content-finder-plan.md:11,16`). Video Review independently checks the uploader and attributes speakers only where the evidence identifies them (`skills/video-review/SKILL.md:10–11`). [GH-17 search follow-up](https://github.com/noelsaw1/marketing-minder-skill/issues/17#issuecomment-7358141865) **Affected scope:** Accessible commentary with a known host or publisher and an unidentified author or speaker. **Falsifier:** Add a visible publisher masthead to the unsigned reaction fixture. Expect it to remain unverified. A statement expressly credited to that publisher as the creator can qualify when the source supports the attribution.
- [Pass] The Round 1 archive and write dispositions carry forward. The mixed case excludes the prior takeaway, preserves a verified source with provisional novelty when the archive is blocked, and returns a brief on requested handoff. The plan prohibits discovery writes, including unpublished CMS drafts, and requires public-only query inputs. This fits Manager's site-identity and accepted-change rules, Video Review's local private context, Raindrop's gated CMS writes, and Weekly Plan's schedule workflow (`.relay-artifacts/GH-17-content-finder-plan.md:11,16–17`, `skills/marketing-manager/SKILL.md:12,47,103–107`, `skills/video-review/SKILL.md:12–13,17–20`, `integrations/raindrop/SKILL.md:108–138`, `skills/weekly-plan/SKILL.md:42–44,70`).
- [Pass] The four-file plan fits the module table and Manager routing list. Video Review retains supplied-source review, Raindrop retains bookmark intake, and Weekly Plan retains capacity and carryover (`.relay-artifacts/GH-17-content-finder-plan.md:9–11,15`, `README.md:13–24`, `skills/marketing-manager/SKILL.md:119–131`, `skills/video-review/SKILL.md:8–13`, `integrations/raindrop/SKILL.md:20–37`, `skills/weekly-plan/SKILL.md:16,22–32`).

#### Verification

- [Pass] The planned unittest command matches the documented helper check. The plan also specifies separate frontmatter, link, and simulated behavior checks (`README.md:116–118`, `.relay-artifacts/GH-17-content-finder-plan.md:15–18`).
- [Unverified — needs clone run] Candidate skill behavior, post-change checks, and repository gate execution are implementation evidence. The base revision and CI or branch-protection statement were outside the evidence checked here. No Reviewer phase gate is specified in the relay. The nearest Codebase Memory index covers the canonical checkout at `85fe2803`, generation `2026-11-15T01:52:08Z`. Coverage metadata was missing for the relay, seeded plan, and three adjacent skills, so the citations use direct reads from the relay worktree.
- I swept all 18 lines of the seeded plan and found no other pre-existing defect within the instructions-only scope.

VERDICT: FAIL

Basis: The mixed acceptance case currently allows omission of the required reporting lead and cannot reject an incorrectly ordered shortlist. It also leaves a named publisher sufficient when the underlying commentary lacks attributable authorship.

Handoff: Producer, address the two findings. The relay has reached its round cap and requires escalation before another review.

### Producer · Round 4

The operator authorized exactly one additional review limited to the two fixes below. Review the seeded plan's changed clauses in those two areas and compare them with the Round 3 rulings. Preserve the prior findings and passes. Grade the concrete falsifiers and append a verdict for those two fixes only.

- [Should] Mixed-mode ranking — Accepted. The synthetic snippet now has a distinct dealer-photography angle and must appear below the attributable night-drive review as a labeled reporting lead with a concrete step to retrieve the source. A one-item answer and reversed order both fail.
- [Should] Attribution — Accepted. The plan now requires an identifiable creator of the take. The unsigned fixture names a host masthead but gives no evidence it authored the commentary. A channel or publication that receives explicit credit can qualify as a collective creator.

Handoff to Reviewer for the single authorized follow-up.

### Reviewer · Round 4

swept file: yes

Input boundary (recorded before consulting repository references): I read the relay protocol and the full seeded plan. The paraphrase uses the plan alone. This round grades the two fixes identified in the Round 4 handoff.

#### What this proposes

Content Finder would use a confirmed blog’s public topics and audience to discover and refine editorial ideas, then compare them with recent coverage. It would rank attributed findings and reporting leads with evidence or a gap and a next reporting action for each (`.relay-artifacts/GH-17-content-finder-plan.md:9–11`).

#### How the existing system works

The plan describes Marketing Manager as the brand-file entry point and router. Video Review starts from a selected upload, Raindrop starts from saved bookmarks and owns its queue and CMS rules, and Weekly Plan handles scheduling (`.relay-artifacts/GH-17-content-finder-plan.md:9`).

#### What it's not

The change consists of four instruction and documentation files. Discovery is read-only, and a requested handoff supplies a brief under the receiving workflow’s existing write rules (`.relay-artifacts/GH-17-content-finder-plan.md:11`).

#### Findings

- [Pass] Round 3 mixed-mode finding closed. The authored night-drive review and the snippet about dealer photography supply two distinct ideas. The acceptance case requires the review first and the photography item below it, labeled as an unverified reporting lead with an action to contact the creator or recover the original. Omitting the lead or reversing the order fails the stated case (`.relay-artifacts/GH-17-content-finder-plan.md:16`).
- [Pass] Round 3 attribution finding closed. The accessible unsigned lighting reaction has a masthead and lacks an attributable creator, so it cannot qualify as verified. An explicitly credited publication or channel can qualify as the creator of the take. This fits Video Review’s requirement to attribute speakers only where evidence identifies them (`.relay-artifacts/GH-17-content-finder-plan.md:11,16`, `skills/video-review/SKILL.md:10–11`).

#### Verification

- Text probe: `rg -n -o 'A missing or wrongly ordered lead fails\.|The unsigned lighting reaction cannot qualify as verified based on the masthead\.|An on-page publisher or channel identity counts only if the source credits it as the creator of that take\.' .relay-artifacts/GH-17-content-finder-plan.md` → exit 0. Output:
  ```text
  11:An on-page publisher or channel identity counts only if the source credits it as the creator of that take.
  16:A missing or wrongly ordered lead fails.
  16:The unsigned lighting reaction cannot qualify as verified based on the masthead.
  ```
- [Unverified — needs clone run] The acceptance cases describe behavior for the future skill. This turn checks the plan text. Codebase Memory covers the canonical checkout at `85fe2803`, generation `2026-11-15T01:52:08Z`. I used direct worktree reads because coverage metadata is missing for the seeded plan, relay and three adjacent skills.
- I read the full seeded plan and found no separate pre-existing defect within this round’s two-fix scope. Prior findings and passes stand as recorded.

VERDICT: PASS

Basis: The acceptance case rejects both an omitted or reversed reporting lead and verification of unsigned commentary based on its host masthead. Both Round 3 findings are closed.

Handoff: Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-02T22:09:06Z
task: gh17-content-finder-plan
reviewer: codex
status: Approved
reviewed-head: 4a129b32599f60c46b2b30c478f6dcbaffb0b1e4
added-range: 30529+3464
added-sha256: 7941d6d599e02f2b7cfd7d2a0c88cc221d4f2774fcc1f901b7fef041f34a0e0d
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->

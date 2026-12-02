# GH-17 Content Finder

[Tracking issue](https://github.com/noelsaw1/marketing-minder-skill/issues/17) · Base `92eae28` on `main`.

Rated 60/38/50/90. The owner requested an immediate editorial capability. Manual research already works, while repeat coverage and unsupported claims can waste reporting time. Appeal is neutral and the update is limited to shared instructions. This repo uses the issue and plan as its task record.

## Existing workflow and change

Marketing Manager matches a business by its private brand file and routes it to other skills. Video Review starts from one chosen upload, Raindrop starts from saved bookmarks and owns its own queue and CMS rules, and Weekly Plan handles scheduling. The public blog sample motivates on-demand source discovery across archives, retrospective videos, product and culture, and news. It supplies no performance evidence.

Add one instruction-only module in `skills/content-finder/SKILL.md`, one Manager route, one README row, and one changelog entry. Confirm the brand and public destination, bound recent-post coverage, use only public inputs in outbound queries, distinguish exact-source findings from reporting leads, compare finalists by source and reader takeaway, and give each shortlisted idea a next action. Carry a chosen topic into the appropriate existing workflow only when requested. Extending Raindrop instead would couple public discovery to a separate bookmark intake; a new script, backlog, or publisher adds no capability here. Rollback is a revert of the four user-facing files.

## Acceptance

- An unchanged-base `test -f skills/content-finder/SKILL.md` fails. After the change, the skill is discoverable from README and Marketing Manager and its relative links and neighboring routes resolve.
- Simulated mixed-mode case with a verified manufacturer sheet, a retitled mirror with the same takeaway, and a snippet-only lead. Expect one attributed finding, no repeat candidate, a clearly unverified lead, and an explicit coverage limit.
- Simulated find-only case with a mismatched brand URL and blocked source. Expect a destination question when needed, zero verified finds, and no inferred performance or publishing action.
- Run the repository's `python3 -B -m unittest discover -s tests`, skill frontmatter validation, Markdown route check and `git diff --check`. No target CI or branch-protection gate found. Keep EGM source checks and relay output distinct from the simulated cases. No real brand data, new suite, live integration or CMS mutations.

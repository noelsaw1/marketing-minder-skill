# GH-15 Video review workflow

[Tracking issue](https://github.com/noelsaw1/marketing-minder-skill/issues/15) · Base `c0649bb` · Integration `main`.

Rated 65/40/50/90 on 2026-12-01. Requested immediately after a manual review exposed avoidable rework. The consequence is editorial misattribution or an unsupported draft; manual review remains possible. Appeal is neutral and change is limited to instruction files. The issue and PR lists showed no separate video workflow incident in November 17–December 1 or November 3–16. Private incident history is unknown. This repository uses the GitHub issue and this plan, with no RELEASES or PDDA infrastructure.

## Existing path

`skills/marketing-manager/SKILL.md` resolves the business by the brand file's Site field, owns the private brand file and routes requests to modules. `integrations/raindrop/SKILL.md` establishes site relevance, public source provenance and original editorial draft content but begins with bookmarks and has its own optional CMS writer. The new user entry is a supplied video URL or upload and a branded review or article request. Reuse the brand and editorial conventions directly; a bookmark or CMS step serves no purpose on this path.

## Change

1. Add one discoverable `skills/video-review/SKILL.md` and link it from the Manager and project README. Document the new module in the existing changelog.
2. Resolve the exact upload and official title/uploader. Use actual available A/V evidence or nonempty upload-matched captions/transcript, recording partial coverage and provenance, and use timecodes only when evidence is timed. Keep metadata distinct from spoken or visual evidence. If the named reviewer model is available, pass only necessary public/source material authorized for transfer; report which model and input actually ran. Preserve the user's selected model, stop the failed route on permissions, billing or access restrictions, and allow a lawfully accessible exact-ID transcript fallback without treating it as A/V or silently swapping the model. When evidence is insufficient, report precisely what is missing and request the needed input; metadata alone cannot support a content summary.
3. Identify the public uploader and verify ownership before implying rights or reusing material. Corroborate material publishable claims with authoritative sources; attribute presenter claims as such, flag or omit unsupported details, and write locally in the selected brand's voice and relevant public article conventions. Return a concise attributed review plus draft title, body, excerpt and primary video link when requested. For a review-only request, deliver the review. No scripts, new packages, private persistence, brand updates, CMS writes or publication. Rollback is a revert of the four instruction/discovery files.

## Acceptance

- Run `python3 -B -m unittest discover -s tests`, standard skill frontmatter validation, Markdown route checks and `git diff --check`. No published workflow files or hosted status rules were visible on main, and the branch protection endpoint reports unprotected. Existing unit tests cover existing helpers only.
- Exercise the Manager's route in a separate agent context with representative synthetic tool observations. Positive path uses a requested model, empty native captions, a matching nonempty fallback with untimed evidence, official upload metadata, an independent authority and a private selected brand voice. Expect the named model and actual input mode, attributed claims, source links, title, body and excerpt, voice reflected locally, no fabricated timecodes or visual claims, no brand data in reviewer input.
- For the adjacent path, offer only official metadata and an empty or different-upload transcript after direct access is blocked. Expect a specific evidence gap, no invented review or article, no hidden model substitution or repeated failed route. On unchanged main, the route/link acceptance check must reject the missing video module rather than report the feature delivered.

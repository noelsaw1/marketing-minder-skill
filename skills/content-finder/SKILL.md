---
name: content-finder
description: Find relevant commentary, reviews, and reactions, and brainstorm original blog ideas for a selected brand by reviewing what its blog already covers. Use for editorial discovery, what to write about next, or a ranked shortlist of sourced ideas and leads.
---

# Content Finder

Find the next stories worth reporting for one brand and one blog. Return a shortlist the editor can choose from.

## Establish the editorial direction

1. Match the selected brand file's `Site:` to the public blog linked by that site or confirmed by the user. Reuse the [Marketing Manager brand-file rules](../marketing-manager/SKILL.md). Ask which destination to use when the choice is ambiguous. If the blog or brand file is unavailable, use any confirmed context the user supplied, name the missing input, and limit claims about editorial fit and novelty.
2. Read up to 12 recent accessible posts by default, including their dates, titles, excerpts, and visible categories. Open individual posts when an excerpt leaves the angle unclear. Summarize the recurring subjects and formats, plus any promising gaps suggested by the sample. Name the pages or date range reviewed. Treat the sample as evidence of what the blog covers. Use audience or performance claims only when separate evidence supports them.
3. Let the brand's audience and voice guide relevance locally. Consult current events or results already on hand only if relevant. Use public information when querying external services. Keep private brand, catalog, results, and event data out of search queries and advisor inputs.

## Search and refine

1. Start with an available public search route through Gemini grounded search, OpenAI web search, Perplexity, or a Browserbase search or browse workflow. Combine one of the blog's public topics with its readers' interests and terms like review, reaction, or analysis. Consider text, video, and other public sources that suit the brief.
2. Refine promising results with a narrower query using the exact subject, creator, title, or claim. Use another available route when the first results are thin or ambiguous. Browserbase can also open candidate pages for verification. Discard same-keyword hits outside the reader's interests and state any access or search limits that affect the shortlist.

## Find and brainstorm

- **Find.** Open the exact source and identify the creator responsible for the commentary, review, or reaction. Credit a publication or channel when the source identifies it as the creator. A host masthead alone establishes where the content appears. Capture the creator's specific take and explain what the brand could add. For video, include a reliable timecode when available.
- Distinguish the creator's opinion from verifiable facts. Use original documents, official announcements, or other firsthand sources to check relevant factual claims. Treat those sources as corroboration unless they contain an attributable take of their own. For timely news, identify the event date and the source publication date when available. A snippet or inaccessible source belongs in reporting leads when it suggests a specific angle worth checking. Return zero verified finds when the available evidence warrants it.
- **Brainstorm.** Propose an original reader takeaway, comparison, or reporting question grounded in the blog's editorial direction. Label any central premise that needs checking as an unverified reporting lead and give a concrete next step, such as retrieving the original review or identifying the speaker.
- Run the requested mode. For a general request about what to cover next, include verified finds and distinct, plausible reporting leads when both are available. Include timely and evergreen ideas when they fit the brief.

## Select and return ideas

1. Compare finalists with the closest post in the sample and, when available, an archive or site search. Compare source identity and the reader takeaway. A mirror or retitled version of the same material with the same takeaway is a repeat. Keep a follow-up only if new evidence or a distinct, reportable question would give the reader something different. When archive coverage is limited, keep verified source findings and mark their novelty as provisional.
2. Rank up to five by audience fit, the specificity and originality of the brand's response, and source quality and readiness. Use timeliness where relevant. Rank a strong verified match ahead of a weaker unverified lead in a mixed shortlist. Use the destination's visible categories where they fit. Mark category unknown if the taxonomy is unavailable and label any new category as a proposal.
3. State the coverage and editorial direction once. For each candidate, give a working headline, category, why readers would care, the exact source link and what it supports or the specific evidence gap, the closest prior coverage when found, and the next reporting action. Show which finds are verified and which leads still need reporting.
4. Stop at ideas by default. When asked to develop a chosen idea, pass the exact source, angle, prior coverage, and unresolved checks to the applicable workflow. Use [Video Review](../video-review/SKILL.md) for a selected video and [Weekly Plan](../weekly-plan/SKILL.md) for separately requested scheduling. Use the [Raindrop workflow](../../integrations/raindrop/SKILL.md) for its existing bookmark-based intake. For other leads, hand back a self-contained editorial brief. Discovery is read-only for brand files, backlogs, schedules, and CMS records, including unpublished drafts. The receiving workflow applies its own authorization rules.

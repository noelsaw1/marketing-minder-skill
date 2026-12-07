---
name: paid-social-cost-calibration
description: Benchmark paid social costs, calculate affordable CPC and CPA from order contribution, and choose a spend or pause threshold. Use for expensive Meta clicks, CPC ceilings, bid controls, and pricing an ecommerce offer for paid acquisition.
---

# Paid social cost calibration

## Establish the baseline

- Read the existing business brand file if available at `brands/<business>/brand.md`. Confirm the offer and market from the live listing, and the objective, optimization event, billing event, attribution window, schedule, time zone, and spend limit from the ad platform. Use a read-only connector or the signed-in Ads Manager.
- Pull campaign and ad-level spend, impressions, link clicks, landing page views, purchases, and attributed revenue over the same dates. Include placements when it helps explain a cost change. Compute link CPC as spend divided by link clicks, link CTR as link clicks divided by impressions, and CPM as spend divided by impressions times 1,000. CPC is undefined with zero link clicks. CPA is undefined with zero purchases.
- Use GA4 campaign tags and Shopify orders to cross-check the funnel. Separate clicks, landing page views, and sessions. Inspect test orders, UTM reuse, attribution rules, reporting delays, and time zones when counts diverge. Keep purchase tests out of sales results. Mark tracking gaps and weak samples explicitly.

## Benchmark the right market

1. Prefer recent first-party benchmark data matching the platform, geography, objective, click definition, time period, and product category. Record the sample, dates, metric definition, and source. A traffic campaign benchmark supplies traffic context for a Purchase campaign.
2. For an enthusiast offer, check both the product category and the community's nearest category. For car-themed tees and mugs, compare apparel and accessories first and broader automotive ecommerce second. Auto repair and parts are a traffic proxy. Check current seller listings for comparable enthusiast products before recommending prices. Match currency, product type, bundle contents, shipping, and sale status. Treat an unmatched bundle or an industry category as a proxy.
3. Start with [WordStream/LocaliQ traffic benchmarks](https://www.wordstream.com/blog/facebook-ads-benchmarks-2026) and [Triple Whale Meta ecommerce benchmarks](https://www.triplewhale.com/blog/facebook-ads-benchmarks) when relevant. Look for current editions. Use published observed metrics and keep medians from different metrics or cohorts separate.

## Work out a price and acquisition ceiling

- **Pre-ad contribution per order** = expected net order revenue after discounts and refunds, excluding tax, minus all variable costs. Include goods, fulfillment, merchant-paid shipping, payment fees, and expected return handling. Count each cost once.
- **Allowable CPA** = pre-ad contribution minus desired post-ad profit per order.
- **Affordable link CPC** = allowable CPA × expected purchases per link click. Use matched click and purchase cohorts or label low, base, and high conversion assumptions. For example, $15 allowable CPA at 1% to 2% conversion supports $0.15 to $0.30 per link click.
- **Minimum realized price** = (fixed-dollar variable costs per order + planned CPA + desired profit) ÷ (1 − proportional deductions). Use the price after discounts and before tax. Apply the formula only when deductions and costs use the same price basis and the denominator is positive.
- Calculate separately for each offer and for a typical order when basket data is available. Report the assumptions and any input still needed. Treat planned spend, a reported CPC threshold, and economic affordability as three separate decisions.

## Apply and verify a stop threshold

- Confirm the scope and what the user means by a ceiling. An average reported CPC limit allows some individual clicks to cost more. For Meta Purchase campaigns, a cost-per-result goal applies to purchases and a bid cap constrains the auction bid. Check the actual objective and billing event in Ads Manager before using either. [Meta Marketing API bid strategies](https://developers.secure.facebook.com/docs/graph-api/reference/adcampaigngroup/)
- When the operator authorizes enforcement, use an account-native pause rule if it exposes the exact link CPC, selected campaign or ad set, and appropriate reporting window. Use a minimum evidence threshold or an explicit spend-risk limit, set a separate zero-click stop when supported, and keep the approved maximum budget and end date. Report evaluation delays and overshoot. Preview the rule where available and read it back after saving.
- In Meta Ads Manager, select the campaign first, then open More → Create a new rule → Custom rule. Search conditions for `CPC` and select **CPC (Link)**. Check the rule for a default lifetime-impressions condition that could put the threshold beyond the test budget. Choose a floor justified by the decision and the sample. For a short test, use a campaign-to-date window and verify the saved scope and condition in Automated rules. Continuous evaluation typically runs every 30–60 minutes.
- If rule creation fails or the account lacks the correct metric, report that clearly. A manual check can use cumulative headroom = ceiling × counted link clicks − eligible spend. A fixed total spend stop is a conservative fallback for the current click count and must be within the scope of the user's authorization. For zero clicks use the agreed no-click loss budget. Verify any budget or status change in the platform and document how to reverse it.
- Report which decision was made, current spend and click count, the applicable threshold, how much more the campaign can spend with no new clicks, and the next evaluation point. If purchases are sparse, report delivery and funnel signals without ranking offers by CPA.

## Save a measurement record

1. Use the destination named for this run, then the destination already recorded for the campaign or in the brand file. Verify the repository and issue, board and card, project and task, or file path before writing. When several records fit, use the one already tracking the experiment. Ask a short question if the choice would change access or visibility.
2. Use a local Markdown file when there is no preferred destination. Keep one file per platform and campaign in the brand's private workspace, for example `brands/<business>/paid-social/meta-<campaign-id>.md`. Append a dated entry to the existing file. If the preferred external tool is unavailable, save locally and give the user the path and the reason the preferred destination is pending.
3. For GitHub, append a dated comment to the existing issue. Create an issue when the user requests one or selects that option. For Trello, Basecamp, or another preferred tool, use its connected integration or signed-in interface to append to the existing card or task. Use the user's authorization and the destination's access controls. Verify visibility before sharing nonpublic campaign or margin data. Preserve the original description and check for a matching campaign, change, and date before retrying a write.
4. Include the date and account time zone, platform, campaign ID and link, what changed and why, old and new budget or rule settings, the reporting window and baseline metrics, attribution caveats, and the next review date. Record spend, impressions, link clicks, CPC, landing page views, purchases and revenue where available. Record spend targets and any overlapping campaigns so actual combined spend can be compared with the approved limit. Use explicit unknowns for missing evidence and distinguish tracked purchases from test orders.
5. Read the saved entry back and return its URL or file path. Use the same record at follow-up so the operator can compare pre-change and post-change results. Save a destination as a standing preference only when the user asks.

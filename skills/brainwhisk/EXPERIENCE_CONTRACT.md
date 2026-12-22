# Experience architecture, human copy and functional prototype evidence

> **Reference / optional tracked schema.** Use the product, copy and task guidance in normal work where helpful. The exact JSON schema and proof files are mandatory only for tracked/audited runs. Preserve real task and copy verification in both modes.

This is the Deep Picasso UX contract, not a layout preset. Read it at `picasso.ux` and both review stages. It adds user and business requirements to the existing Creative Ambition, signature moment, visual exploration, motion, variants and Live gates. A design must satisfy both creative excellence and effective task completion; neither compensates for failure of the other.

## Before art direction: one shared experience plan

In Studio/full, consume Sherlock's existing positioning, real market/search findings, factual source log, content strategy and site architecture. Do not repeat research or regenerate incompatible positioning. In standalone design, use the actual brief, existing site and assets, and the selected Product Marketing, Content Strategy and UI/UX Pro Max skills to establish the minimum sufficient equivalent. Read each selected entrypoint and record actual contribution. Quick localized work uses compact planning and targeted checks, not a forced deep campaign.

Identify the audience, jobs to be done, business goal, real content, language, tone, conversion routes, critical views/states, navigation and responsive behavior before visual composition. Separate requirements from the **visual** solution: a customer needs to find a product and buy it; how the catalog is presented can be radically different between creative concepts. Do not dictate a hero, grid, number of sections, generic site template, palette, font or aesthetic. Preserve existing verified SEO URLs where appropriate. A conversion hypothesis is not evidence that a specific layout converts better. Use actual project analytics only if available and authorized.

### Scope-specific functional architecture

Choose the actual product and scope rather than applying a commerce checklist everywhere.

- Full store: make products and the main shopping action immediately understandable and easy to reach from the opening view. Use clear catalog/category navigation, suitable search and filters when useful, real product name/image, price, quantity/weight or variants where applicable, availability when known, product detail, add-to-cart or a clear route to selection, editable cart and checkout entry. Reach merchandise early in the normal scroll, without requiring the visitor to sit through long stories or motion. Editorial storytelling can remain expressive around the shopping path. Decide whether search, filters, quick-add, account, wishlist, shipping estimate and other capabilities actually serve this catalog; do not invent complexity. Show relevant ingredients/allergens, sizes, payment/shipping/returns information only when verified or explicitly pending. Simulate checkout entry locally; never perform a real purchase, charge, submission, or transmission of personal data. A checkout view/entry may be a local simulation or a clearly scoped non-transactional handoff state. Include empty/error/disabled/out-of-stock states when relevant. The five roles can share routes (e.g. a cart drawer or category tab is a real state).
- Booking, lead-generation, content, application or other products: choose their own crucial tasks, screens and states. No fictional store controls or conversion funnel where irrelevant.
- Partial redesign: declare precisely what is and is not in scope and test the relevant journey, including a safe stub for interfaces outside the prototype scope. No unnecessary whole-store recreation.

### Copywriting: use the brand's actual voice, not AI filler

Derive language and tone from supplied material and verified project sources; distinguish product facts from creative language. Resolve conflicting founding dates, product names, prices, weights, claims, delivery terms, addresses and reviews against authoritative evidence, or omit/mark pending. Do not write claims simply because a competitor or model suggested them. Use natural local idiom and read the complete copy aloud mentally in the target language; avoid awkward literal translations, manufactured heritage, poetic slogans for every section, stacked adjectives, meaningless badges and exposition about the prototype. One memorable editorial title is often stronger than ten. Navigation, category names, product facts, labels, buttons, forms, errors, prices and checkout microcopy should be direct and actionable. Let photos, craft, motion and typography carry emotion too. Don't make copy uniformly plain or remove brand character. Use SEO intent naturally, not keyword stuffing or an H1 that obscures the offer. Keep prototype/variant instructions and diagnostic labels outside the simulated customer-facing page (a discreet external preview notice is appropriate). Test Greek/other target typography with real strings, accents, inflection and long product names; no arbitrary English fallback. Do not use fake testimonials, urgency, statistics or trust badges.

Record the actual `picasso.ux` artifact `experience-plan.json`. All values below are illustrative schema, not claims or prescribed page structure. Use distinct view and task IDs. Each view is a real screen/state, not necessarily a route.

```json
{
  "project_kind":"commerce",
  "scope_kind":"full",
  "scope_description":"actual requested design and prototype scope",
  "audience":"actual audience",
  "primary_goal":"main user/business outcome",
  "locale":"actual locale",
  "voice":"specific localized voice and examples to avoid",
  "navigation_strategy":"actual route, taxonomy, responsive nav and search decision",
  "primary_task_access":"how a visitor finds the main action without unnecessary scroll or animation",
  "content_strategy":"content priority and sourced messaging",
  "conversion_strategy":"task-based conversion hypothesis and tradeoffs",
  "prototype_boundary":"local simulated experience, never real transactions",
  "transactions_simulated":true,
  "verified_facts":[{"id":"fact-a","fact":"verified exact brand/product fact","source":"actual source or user-supplied evidence"}],
  "unknown_facts":["conflicting or unconfirmed claims to omit/resolve"],
  "views":[{
    "id":"home","role":"home","route_or_state":"actual home route/state",
    "purpose":"why it exists","entry_point":"how visitors reach it",
    "primary_action":"plain actionable label","heading":"actual proposed heading",
    "copy_intent":"purpose, tone, and key microcopy",
    "claim_ids":["fact-a"]
  }],
  "journeys":[{
    "id":"find-item","kind":"discover","goal":"find appropriate product",
    "steps":[{"view_id":"home","action":"specific observed interaction to exercise","expected":"observable outcome"}]
  }]
}
```

Project kinds: `commerce`, `lead-generation`, `booking`, `content`, `application`, `other`. Scope kinds: `full`, `partial`; partial requires nonempty `scope_exclusions`. Verified facts may be empty; unknown facts list may be empty when none identified. All factual references in `claim_ids` must exist in the source log. A full commerce plan must cover view roles `home`, `catalog`, `product`, `cart`, `checkout-entry` and journey kinds `discover`, `product-selection`, `cart-update`, `checkout-entry`, each exercising its actual destination. Include additional critical views/tasks where the brief warrants them. Include checkout entry but no production payments even if checkout UI itself is out of scope. Copy and design concepts may diverge aesthetically, but their declared critical-view IDs must match this plan.

## Before Live and after accepted edits: real browser checks

At `picasso.critique` use the selected Taste, frontend-design and Playwright skills while inspecting the actual concept renders; Impeccable is used for native Live only. At `picasso.visual-qa` use existing Web Design Guidelines and Playwright after Live. Review copy on every critical view in context (not just a standalone copy deck) and exercise each declared task on desktop and mobile, including every action/expected outcome, using actual browser actions, keyboard and relevant pointer/touch states. In commerce run discovery/category or search where provided, product options and adding to cart, quantity/removal/total updates and checkout entry without transmission or real purchase. Check no inaccessible/hidden primary task, delayed interaction due to effects, dead buttons, wrong totals, broken nav, invented claims, misleading controls, awkward wrap or missing states. Distinguish observed functional prototype behavior from production integration; prototype data is not production inventory.

Use shared reusable test routines, separate browser contexts and evidence files with real test results. Run independent read-only inspections against a frozen build concurrently when available and beneficial, but only parent edits. It is not necessary to duplicate large screenshots or redo market research. Re-run affected journeys after accepted edits; unchanged tests may be reused only if verified unchanged for the exact build, viewport and task. Never claim outdated behavior as current. Keep browser QA outside an active unaccepted Live generation.

For **each** render in both `pre-live-review.json` and `visual-qa.json`, add the following object fields alongside all existing creative/visual evidence:

```json
{
  "primary_task_discovery":"actual observation of how first-time visitors find the main task without waiting for a visual sequence",
  "copy_review":{
    "method":"actual editorial and factual review",
    "locale_check":"actual language/typography inspection",
    "voice_check":"specific natural phrasing vs generic/artificial copy",
    "hierarchy_check":"useful headings, actionable labels, clear proposition and no filler",
    "changes":"concrete revisions or evidence-based reason none needed",
    "ready":true,
    "unresolved_claims":[],
    "internal_placeholder_visible":false,
    "checked_fact_ids":["fact-a"],
    "samples":[{"view_id":"home","visible_text":"actual rendered copy","purpose":"why this text belongs","observation":"specific finding"}]
  },
  "journey_checks":[{
    "journey_id":"find-item",
    "viewport":"desktop",
    "evidence":"/actual/private/browser-test-report-or-trace",
    "test_observation":"actual device/browser interaction and outcome",
    "steps":[{"view_id":"home","observed":"actual observed result","passed":true}]
  }],
  "unresolved_material_functional_defects":[]
}
```

Repeat samples for all planned views, and every journey on both `desktop` and `mobile` with the exact ordered planned steps (all passing). The evidence may be one shared actual browser report with identifiable results, a trace or specific captures. Record the observed actions/outcomes, not merely a screenshot of a homepage or a claim that tests passed. Resolve material defects before inviting the operator into Live and again after accepted edits. These structural checks cannot prove truth, copy quality, actual conversion rates or real backend integration.

## Iteration without losing creative character

Keep visual ambition and signature moments intact while fixing content hierarchy, navigation, product discovery and actual user tasks. Do not simplify every concept into a standard template. On copy-only feedback, fix affected strings/claims and review downstream; on task failure, adjust the affected architecture/implementation and rerun the gates; re-research or restart art direction only for actual evidence/brief gaps or material changes. Retain prior valid research and prototypes. Handoff includes the experience plan, source log, localized copy, real browser checks, unresolved non-material limitations and production integration boundaries.

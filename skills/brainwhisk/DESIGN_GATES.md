# Picasso: research, creative proof and real Live Mode

This contract supersedes any older optional-HTML-fallback wording for substantial design work. Deep design selects Live by default; quick design selects Live when the operator requests it (`--feature live`). A quick localized change does not require the entire deep pipeline. Never run Live against the public client website.

## 0. Mandatory specialist execution — NO substitutes

Every dependency selected by the Picasso plan is mandatory, including Emil UI Research, UI/UX Pro Max, Idea Refine, Taste, Anthropic Frontend Design, Impeccable, Web Design Guidelines and Playwright. Optional features only control which extra specialists enter the plan; once selected, they are required. Web search, HTML/CSS, browser captures, hand-written design and self-review are tools, not replacements for these skills.

Run `runner.py prepare RUN_ID picasso` BEFORE any design claims as an internal read-only validation. Use the actual standard Skills CLI installations already on the host. Each mandatory skill must match the registered source/path/name, have required resources and pass the pinned-file integrity check. Do not download or stage another copy, demand manual preparation or require a second approval of operator-installed ordinary skills. No `--fallback`, no limited outcome; missing or invalid required skill blocks design. The check is local, not proof of upstream freshness or real browser/research access. Legacy cache-backed runs retain their previous 24-hour review policy.

Taste uses the official compact installed skill directory with required scripts and guides (Node 22+). Native Impeccable requires its complete actual reviewed distribution, observed version, runtime and Live reference, not a generic replacement. Inspect and activate native packages only when missing and specifically authorized; no ordinary-skill cache required. Supply actual installed evidence with `runner.py prepare RUN_ID picasso --external-evidence impeccable=/private/impeccable.json`. Record `repo`, actual installed `version`, `reviewed: true`, actual `authorization`, actual `verification`, complete `distribution_path`, actual `entrypoint` and `skill_name` if not specified in the registry. Include `upstream_commit` if known; no Git HEAD check is necessary for the installed-first path. The validator checks skill identity, installed scope and distribution fingerprint. Previously verified unchanged native evidence can be reused; still observe actual runtime/version and Live in the current host. If a runtime cannot be made available, mark blocked.

Read and apply each selected SKILL.md and necessary references. At each verified Picasso stage supply `--usage /private/stage-usage.json`, an object keyed by **every** selected skill ID. Each value has `entrypoint`, `sha256` exactly as claim returned, `instructions_applied` (specific upstream instruction), `contribution` (what that instruction changed in the output), and `evidence` (actual nonempty file path to its contribution). This is an auditable usage ledger, not proof by itself that the agent actually followed the instructions. Include actual paths/versions and contributions in the operator report. Do not invent usage, approval, runtime status or evidence.

## 1. Research before code — the design evidence gate

Read [ART_DIRECTION.md](ART_DIRECTION.md) to expand a short project brief without imposing a fixed aesthetic. Use existing project context and user priorities, not a fully prescribed operator prompt.

Use actual host search and visual browser. Separate Sherlock's market/SEO/competitor context from Picasso's aesthetic benchmark. A competitor is optional for visual inspiration and can only enter a concept if it independently meets the same craft standard. Never require visually weak competitor sites in the reference-to-decision matrix.

Translate the project, broad product category, user tasks and desired visual qualities into English search terms. Make truly global queries without the client region or local-language filters. Discover excellent adjacent categories/analogous user journeys and unrelated sectors, including international independent agencies and portfolios, galleries and actual websites. Search other relevant languages or markets when useful. Follow gallery thumbnails to real inspected screens. If weak results, widen categories and search for the specific craft/technique (composition, typography, art-directed photography, motion, product discovery, etc.). Do not let weak local competitors or one gallery set the visual standard. A niche product can take inspiration from strong brands selling different but analogous products. No predetermined style.

Capture actual screenshots and specific treatments of hierarchy, typography, composition, image framing, interactions and other observed elements. Classify each reference explicitly: `inspiration` only if a concrete high-quality technique merits transferring, `market` for commercial/UX context, `avoid` for weak/clichéd treatment. Rejected references never count toward the positive shortlist. For global discoveries record the actual search query, language code and global scope; do not invent provenance. Deep design requires six distinct shortlisted inspiration domains and screenshots, including at least two adjacent-category/analogous-task domains, three unrelated domains across at least two sectors, and three domains found via global searches covering adjacent and unrelated sectors. At least two distinct English global queries must yield distinct inspiration domains. The remainder can come from operator references, local examples or any other strong source. No direct competitor quota. Also complete all discovery-channel audit rows in RESEARCH.md and capture at least 12 distinct real brand/project domains and images (aim for 20). Inaccessible platforms are reported and replaced with concrete accessible discovery routes, not mandatory blockers. Galleries, component screenshots and market-only inspection do not count toward the 12 actual design candidates; at least two discovery channels must link captured visual evidence. Counts alone never prove good design: continue targeted exploration if the positive shortlist is mediocre or insufficient. See RESEARCH.md for exact recorder arguments.

Use the existing research recorder, then export its actual record as JSON (not merely the coverage summary):

```bash
python3 "$BW/tools/research.py" --project "$PROJECT" show RESEARCH_ID > "$PROJECT/design-research.json"
python3 "$BW/tools/research.py" --project "$PROJECT" coverage RESEARCH_ID --depth deep
```

Keep human-readable research and screenshots private. For tracked deep work pass the actual JSON record as `picasso.references` finish artifact. Missing browser, weak references or insufficient screenshots means blocked; do not jump to HTML and label research verified.

## 2. Live readiness before prototyping

Check the installed native Impeccable skill and runtime, exact version, and latest reviewed upstream setup. If missing, inspect the approved package and launch its authorized project installer using providers.py (see INTEGRATIONS.md). If a native skill is already installed, verify it can be used, its provenance/version and actual runtime; do not duplicate it. Read its installed Live reference and run a harmless version/status probe. Some Codex sessions need reload or local networking permission. Request only necessary host permissions; never bypass sandbox/security or trust unreviewed hooks. Record this actual JSON artifact at `picasso.live-ready`:

```json
{
  "provider_version": "actual reviewed version",
  "skill_path": "/actual/installed/impeccable/SKILL.md",
  "runtime_path": "/actual/installed/runtime",
  "live_reference_path": "/actual/installed/reference/live.md",
  "probe_command": "actual command",
  "probe_result": "actual observed output",
  "runtime_verified": true
}
```

Example paths/values are placeholders. If the runtime is not functional, stop and resolve the blocker. Separate HTML files are not a substitute.

## 3. Art direction, not themed templates

Before implementation produce a reference-to-decision matrix and 2–3 genuinely different visual concepts. Each has a brand-specific original creative idea, actual commercial/user fit and tradeoffs. At least three distinct shortlisted inspiration domains per concept; choose the strongest observed principles, not prescribed categories or direct competitors. Market-only, rejected or unclassified references cannot dictate art direction. Explain the individual observed principle and how you transform it—a collage or near-copy does not count. Compare the concepts on hero structure, page narrative/sequence, product discovery, imagery/art direction, typographic rhythm and signature interaction. At least three structural axes must differ and the hero structure or narrative must change; swapping fonts, names, imagery or accent colors on an identical layout is not a new direction.

Do an explicit negative-reference pass: identify the cliché layouts/visuals in the domain, write what this project will avoid, and propose at least one idea it could use uniquely. A familiar card grid, logo over panorama, stock-food hero, identical strips and big rounded CTA are not inherently wrong, but must have a concrete user/brand reason, not the agent's default. Do not prescribe a famous designer's exact visual assets or visually indistinguishable website. Use actual permitted product images, brand assets and content. If no approved assets exist, use honestly labeled original/placeholder art.

Use this `picasso.creative` artifact schema (fill the actual data, and repeat 2–3 concepts with distinct IDs):

```json
{
  "brief":{
    "objective":"project goal",
    "audience":"actual audience",
    "primary_task":"main user task",
    "brand_context":"actual identity, assets and constraints",
    "style_intent":"project-specific visual hypothesis",
    "style_origin":"mixed",
    "scope":"design scope",
    "critical_views":[{"id":"main","purpose":"representative critical screen"}]
  },
  "two_concepts_reason":"only include if presenting two rather than three",
  "recommendation":"direction-a",
  "recommendation_reason":"actual tradeoff tied to business goals",
  "rejected_generic_patterns":"specific common patterns considered and rejected",
  "concepts":[
    {
      "id":"direction-a", "name":"actual direction",
      "brand_specific_idea":"original project-specific idea",
      "business_fit":"why this serves users", "tradeoffs":"real tradeoffs",
      "hero_structure":"composition and hierarchy",
      "page_sequence":"distinct section narrative",
      "product_discovery":"how users explore or buy",
      "imagery_direction":"photo framing/treatment",
      "typography_rhythm":"hierarchy, scale, spacing",
      "signature_interaction":"meaningful distinctive interaction",
      "reference_to_decisions":[
        {"source_id":"actual-source-id", "principle":"observed detail", "decision":"original application"}
      ]
    }
  ]
}
```

The example is intentionally incomplete; the validator requires the resolved project-specific brief, style origin (operator, brand, research or mixed), declared critical views, 2–3 concepts (and a reason for only two), at least three distinct references each and substantive structural differences. Do not select a global style preset. The agent determines real critical views for the scope, not merely a homepage. It validates structure, not creative quality. If art directions are generic or too alike, reject and rethink before making more code. Do not ask the operator to invent the layout; allow the operator to judge actual high-quality alternatives.

## 3a. Visual exploration — before full prototypes (deep)

Create actual rendered artboards for every creative concept; compare the first viewport/composition, typographic hierarchy, image treatment, brand fit and visual rhythm with the actual shortlisted reference images. Use authorized available image generation for concept sketches if suitable; otherwise make local low-cost visual artboards with real permitted assets and text/layout studies. Do not require a separate installation, activation, paid service or private data transfer. Do not use a generated mockup as the real client product, actual browser screenshot or source asset. A separate review pass (independent reviewer where supported, otherwise distinct self-review) must reject generic or overly similar artboards and revise them. No full prototype or production build yet. Record `picasso.visual-exploration` as JSON:

```json
{
  "generation_method": "image-generation | local-artboards | mixed (choose actual value)",
  "capability_note": "actual generator/tool or reason for local artboards",
  "review_method": "actual independent or separate visual review",
  "unresolved_material_visual_defects": [],
  "artboards": [{
    "concept_id": "direction-a",
    "image": "/actual/private/visual-artboard.png",
    "visual_hypothesis": "specific composition and narrative",
    "imagery_plan": "specific photo framing and provisionally labelled visuals",
    "reference_comparison": "observed similarities, meaningful transformations and divergences from recorded sources",
    "review_findings": "actual visual findings and tradeoffs",
    "changes": "revisions made or evidence-based reason none needed",
    "decision": "ready"
  }]
}
```

One distinct actual image per concept, with all concepts represented. If a direction is weak, revise it or mark blocked rather than claiming `ready`. No user approval is required at this internal checkpoint. All JSON examples show schema, not values to copy.

## 3b. Creative review of rendered prototypes — before Live (deep)

After development of the local concept prototypes, use Impeccable and Playwright during `picasso.critique` to open, capture and inspect the actual browser-rendered directions on desktop and mobile. Compare each actual render side by side with its approved-for-prototyping artboard and shortlisted reference captures. Assess whether it carries the intended composition, imagery, distinctive brand idea and functional primary task; identify generic patterns and actual fixes (not simply palette/name changes). If weak, rework within retry limits before allowing Live. Prefer a genuinely separate read-only reviewer if supported; otherwise do a separate critique pass. The final responsive/interaction QA after Live remains unchanged. Record the required `pre-live-review.json`:

```json
{
  "review_method": "actual reviewer and visual comparison method",
  "unresolved_material_visual_defects": [],
  "renders": [{
    "concept_id": "direction-a",
    "desktop_screenshot": "/actual/private/desktop.png",
    "mobile_screenshot": "/actual/private/mobile.png",
    "artboard_comparison": "specific match or justified adaptation",
    "reference_comparison": "what survives from observed sources and what is original",
    "brand_specific_strength": "recognisable useful visual idea",
    "genericity_check": "actual weak patterns observed or reason they are absent",
    "changes": "concrete revisions or evidence-based reason none needed",
    "decision": "ready"
  }]
}
```

Include all concepts, distinct actual browser screenshots, no recycled artboard images, no unresolved material visual defects. If no candidate meets the brief, reject/retry or block; do not present superficial concepts just because the runtime works. The validator verifies presence, correspondence and distinct image files, not subjective creative excellence.

## 4. Render real previews and start the real interactive session

A modular HTML/CSS/JS prototype is valid local source. It is not the final delivery or Live Mode by itself. Use a simple existing dev server or local static host, verify the actual routes, then **open** the appropriate browser preview, not just emit file paths or URLs. A working loopback URL in an agent's remote environment is not necessarily reachable from the operator's browser. Verify runtime location and operator access: on a local Mac open the actual localhost app URL in the user's browser; on a remote/cloud host use its supported private forwarded port or preview capability, if available. If absent, tell the operator exactly why, ask for a supported preview environment, or stop until a supported preview is available. Do not use a public tunnel or publish client material without explicit authorization. Do not kill unrelated dev servers, wipe previous prototypes, or delete user files without permission.

Follow the **installed version** of Impeccable's Live reference and actual runtime outputs. Official current integrations are documented at:
- https://impeccable.style/docs/live/
- https://impeccable.style/docs/generate/
- https://github.com/pbakaus/impeccable/blob/main/skill/reference/live.md

In Codex, invoke `$impeccable live` within the active project's agent session (or `$impeccable generate 3 ...` to compare a named element). The native skill starts the local helper; verify actual runtime, app URL and browser overlay. A static page or running HMR server can work. Current upstream boot uses the approved native executable's `live --allow-missing-context --dev-url --auto-config`; follow its real response and version-specific setup, including local app target and sandbox approvals as needed. Open the **app page**, not helper port, and service the native polling loop in the same foreground Codex session as documented. Do not invent the helper's port, fake controls, or simulate Live with a screenshot gallery. When user selects a section/requests variants, handle the actual event and reply through the native skill; continue polling for further interactions. Keep the session open while the operator compares; use documented status/resume if interrupted. Only close after actual operator choice/exit and perform provider cleanup. Do not snapshot unaccepted temporary variants when the live reference prohibits it. Re-check actual source and responsive behavior after acceptance.

Distinct full-site directions can be prepared as initial local previews; Live is for interactive comparison/refinement of the page and actual choices in the browser, not a magical guarantee of an original art direction. Use appropriate page-wide Steer and targeted generate/live to refine the composition, hierarchy and key sections. Avoid confining design work to one product card. Show and explain how to use the controls, confirm the operator actually has access. The operator must actually see and interact with Live when selected.

At `picasso.live`, keep stage running while waiting for the operator. Finish verified only using actual session evidence such as:

```json
{
  "page_url":"http://127.0.0.1:actual-port/",
  "provider_version":"actual version",
  "boot_command":"actual command", "boot_result":"actual output",
  "overlay_observed":true, "poll_observed":true,
  "overlay_screenshot":"/actual/private/screenshot-of-controls.png",
  "poll_event":"actual session/event evidence (redact tokens)",
  "operator_preview_access":"actual browser/forwarded preview confirmation",
  "operator_action":"accepted", "selection":"actual accepted/discarded/finished decision"
}
```

Allowed operator actions are accepted, discarded or finished. Do not manufacture an operator action. A browser or Live failure blocks the stage; do not mark it limited or verified.

## 5. Real visual critique and quality gate

Run visual quality inspection before presenting to the operator. Use an independent read-only visual reviewer on actual captured previews when the host supports delegation; otherwise do a separate critique pass. Ask what is concretely distinctive for the business, what generic patterns remain and whether product/buy task stays usable. Reject cosmetic-only variants, unnecessary ornamentation, decorative filler and layouts that resemble default AI templates. Rework actual composition, not just labels. If the user rejects the aesthetic, record specific feedback and investigate fresh reference domains/techniques; do not recycle the same two concepts with new copy. Preserve the old prototypes for comparison unless deletion authorized.

Capture actual desktop and mobile evidence for each direction before or after the appropriate Live event according to upstream rules. Record the actual reachable local preview and operator access evidence. `picasso.visual-qa` verified artifact:

```json
{
  "critique_method":"actual independent/manual visual review",
  "brand_specific_strength":"specific original concept and user benefit",
  "generic_patterns_rejected":"specific flaws caught and corrected",
  "critical_flow_check":"actual observed tasks and responsive checks",
  "preview_url":"actual accessible browser preview",
  "preview_reachable":true,
  "preview_access_evidence":"operator-side access evidence; not merely curl in sandbox",
  "unresolved_material_visual_defects":[],
  "renders":[{
    "concept_id":"direction-a",
    "desktop_screenshot":"/actual/desktop.png",
    "mobile_screenshot":"/actual/mobile.png",
    "visual_observation":"specific observed result",
    "critical_views":[{
      "view_id":"main",
      "desktop_screenshot":"/actual/desktop.png",
      "mobile_screenshot":"/actual/mobile.png",
      "visual_observation":"specific main screen observation"
    }]
  }]
}
```

Include all actual concept IDs and distinct screenshots. Every render also includes a `critical_views` array matching the declared brief, each object with `view_id`, `desktop_screenshot`, `mobile_screenshot` and `visual_observation`; capture every relevant screen for each concept. The overview preview can reuse its own corresponding critical-view screenshot pair, but different critical views must have different captures. Never certify subjective creativity or provenance from JSON. The runner validates minimum proof structure and prevents silent limited results, not whether an agent's statements are true. If material defects remain, rework or mark blocked. Final design selection is a separate human gate; production cannot start until approved.

## Reduced scope

Picasso refuses limited outcomes and dependency fallback even if an agent supplies a confirmation string. Fix the blocker or record blocked/failed. No placeholder JSON, simulated screenshots, or falsely recorded authorization. Existing runs on an older manifest must start a new run under the changed registry, reusing verified relevant research/prototypes without deleting them.

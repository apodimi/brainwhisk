# Picasso: research, creative proof and real Live Mode

> **Tracked-mode evidence reference.** Native visual research, creative quality, actual task QA, Live and explicit approval are normal outcome requirements. The exact stages, numeric research minimums, JSON schemas, per-skill usage and validators below apply to explicitly tracked/audited runs only. Normal work uses real evidence and a concise handoff, not these administrative gates.

This contract supersedes any older optional-HTML-fallback wording for substantial design work. Deep design selects Live, motion and focused variants by default; quick design selects these only when requested. Motion specialists must explore, plan and review the experience; motion itself is not compulsory. Component-library specialist access remains conditional on relevance and authorization. These defaults select existing skills, not new providers. A quick localized change does not require the entire deep pipeline. Never run Live against the public client website.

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

Read [LIVE_SESSION.md](LIVE_SESSION.md), the mandatory native lifecycle coordination contract, in addition to the actual installed version reference. Validate the ability to open the operator-accessible browser, service a long-running foreground poll and use authorized local networking before expensive prototyping. The parent owns Live; read-only readiness is not a running Live session.

Check the installed native Impeccable skill and runtime, exact version, and latest reviewed upstream setup. If missing, inspect the approved package and launch its authorized project installer using providers.py (see INTEGRATIONS.md). If a native skill is already installed, verify it can be used, its provenance/version and actual runtime; do not duplicate it. Read its installed Live reference and run a harmless version/status probe. Some Codex sessions need reload or local networking permission. Request only necessary host permissions; never bypass sandbox/security or trust unreviewed hooks. Record this actual JSON artifact at `picasso.live-ready`:

```json
{
  "provider_version": "actual reviewed version",
  "skill_path": "/actual/installed/impeccable/SKILL.md",
  "runtime_path": "/actual/installed/runtime",
  "live_reference_path": "/actual/installed/reference/live.md",
  "probe_command": "actual command",
  "probe_result": "actual observed output",
  "host":"actual host",
  "browser_capability":"actual operator-accessible browser/preview capability",
  "poll_capability":"actual supported foreground/yielded poll transport",
  "network_readiness":"observed authorized runtime/network readiness",
  "runtime_verified": true
}
```

Example paths/values are placeholders. If the runtime is not functional, stop and resolve the blocker. Separate HTML files are not a substitute.

## 2a. Experience architecture and natural copy before art direction

At `picasso.ux` complete [EXPERIENCE_CONTRACT.md](EXPERIENCE_CONTRACT.md), using Sherlock's verified discovery when present and the existing Content Strategy/Product Marketing and UI/UX Pro Max skills on deep design. The `experience-plan.json` declares scope, language/voice, real verified/unknown facts, critical user journeys, view IDs, navigation, priority actions and conversion hypothesis. No generic page layout or predetermined aesthetic. All art directions preserve the same critical tasks while remaining freely distinct visually. Local prototypes never perform real transactions or submit personal data. Quick localized work remains lightweight.

## 3. Art direction, not themed templates

Resolve the project-specific visual ambition first: what should a visitor feel, remember and recognize, and what visual experience would meet that goal? For an ambitious brief, professional but ordinary is not enough. Treat cinematic, editorial, playful, quiet, luxury or any other art direction as project-dependent, not universal defaults. Invent a signature moment grounded in the brand: a composition, art-directed image sequence, spatial narrative, typographic gesture, or purposeful interaction. Describe an observable test for that moment, beyond the standard UX checklist.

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
    "visual_ambition":"specific memorable visual experience and expected emotional impact",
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
      "emotional_intent":"desired response in the audience",
      "signature_moment":"specific recognizable visual or interactive moment",
      "ambition_test":"observable visual criterion tied to this brief",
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

The example is intentionally incomplete; critical view IDs must match the verified experience plan. The validator requires the resolved project-specific brief, style origin (operator, brand, research or mixed), declared critical views, 2–3 concepts (and a reason for only two), at least three distinct references each and substantive structural differences. Do not select a global style preset. The agent determines real critical views for the scope, not merely a homepage. It validates structure, not creative quality. If art directions are generic or too alike, reject and rethink before making more code. Do not ask the operator to invent the layout; allow the operator to judge actual high-quality alternatives.

## 3a. Signature experience direction — before artboards (deep)

Use the actual selected Emil Find Animation Opportunities and Design Engineering skills before visual exploration. For every concept decide whether expressive motion or deliberate stillness better realizes the brief. Examine transitions between sections, visual pacing, object/image framing, scroll narrative and interaction feedback as appropriate. For a cinematic direction, a sequence of deliberate still frames, light, crops and pacing matters more than a random parallax effect. Do not prescribe video, animation libraries, scroll locking, hero effects or extra features by default. Keep the primary task accessible; design an equivalent reduced-motion experience. Record `picasso.motion-direction`:

```json
{
  "moments": [{
    "concept_id": "direction-a",
    "approach": "motion",
    "experience_moment": "specific signature moment in the user journey",
    "behavior": "actual composition/state sequence, timing and trigger or deliberate stillness",
    "task_value": "how it supports or preserves the main task",
    "reduced_motion_plan": "equivalent accessible experience",
    "rationale": "why this approach best fits the brief"
  }]
}
```

Include every concept; approach is exactly `motion` or `stillness`. Stillness is valid only when a specific creative case is made, not as a shortcut around the selected specialist. Keep execution proportional to the scope.

## 3b. Visual exploration — before full prototypes (deep)

Explore two or three deliberately different, lightweight rendered composition studies per concept (first viewport or the signature scene, not whole sites). Change meaningful art direction such as scale, framing, visual rhythm and spatial layout rather than colors. Choose the most distinctive study; reuse its image as the selected artboard if it already meets the brief. Create actual rendered artboards for every creative concept; compare the first viewport/composition, typographic hierarchy, image treatment, brand fit and visual rhythm with the actual shortlisted reference images. Use authorized available image generation for concept sketches if suitable; otherwise make local low-cost visual artboards with real permitted assets and text/layout studies. Do not require a separate installation, activation, paid service or private data transfer. Do not use a generated mockup as the real client product, actual browser screenshot or source asset. A separate review pass (independent reviewer where supported, otherwise distinct self-review) must reject generic, overly similar or under-ambitious artboards and revise them. Compare visual craft to the strongest actual references and the project-specific ambition, not just to the other weak draft. A high usability score cannot compensate for a bland creative result. No full prototype or production build yet. Record `picasso.visual-exploration` as JSON:

```json
{
  "generation_method": "image-generation | local-artboards | mixed (choose actual value)",
  "capability_note": "actual generator/tool or reason for local artboards",
  "review_method": "actual independent or separate visual review",
  "unresolved_material_visual_defects": [],
  "studies": [{
    "concept_id": "direction-a",
    "image": "/actual/private/study.png",
    "composition": "specific different first-view or signature composition",
    "decision": "selected",
    "reason": "actual comparative visual reason"
  }],
  "artboards": [{
    "concept_id": "direction-a",
    "image": "/actual/private/visual-artboard.png",
    "visual_hypothesis": "specific composition and narrative",
    "imagery_plan": "specific photo framing and provisionally labelled visuals",
    "reference_comparison": "observed similarities, meaningful transformations and divergences from recorded sources",
    "review_findings": "actual visual findings and tradeoffs",
    "creative_ambition_check": "comparison against project ambition and strongest reference captures",
    "signature_moment_visible": "where the memorable idea can actually be seen",
    "ambition_met": true,
    "changes": "revisions made or evidence-based reason none needed",
    "decision": "ready"
  }]
}
```

Two to three distinct study images per concept, exactly one with decision `selected` and the others `rejected`; one distinct selected/revised artboard image per concept, with all concepts represented. If a direction is weak, revise it or mark blocked rather than claiming `ready`. No user approval is required at this internal checkpoint. All JSON examples show schema, not values to copy.

## 3c. Focused variations and experience verification — after prototypes (deep)

Use the selected Emil Prototype skill to compare at least two focused alternatives for a critical layout or signature interaction. Reuse shared source and assets; do not generate more full sites or duplicate the later native Live session. Record `picasso.alternative-prototypes` as JSON with `concept_id`, `target`, `hypothesis`, `review_method`, `decision_reason`, `selected` (selected variant ID), and `variants` (two or three objects with `id`, actual distinct browser capture `image`, `meaningful_difference`, `observed_tradeoff`). Record actual skill contributions in the usage ledger. Use the three selected Emil motion specialists to implement and review the planned experience (or verify the justified static composition). Inspect actual browser behavior, timings, inputs, task flow and reduced-motion behavior; screenshots alone cannot prove animation behavior. A short browser trace/video is useful if available. If a direction needs changing, retry the relevant earlier stage instead of silently abandoning the creative idea. Record `picasso.motion`:

```json
{
  "moments": [{
    "concept_id": "direction-a",
    "approach": "motion",
    "observed_behavior": "actual browser-observed states, timing and interaction",
    "task_check": "observed primary task remains usable",
    "reduced_motion_observation": "actual browser test result",
    "reduced_motion_verified": true,
    "review_findings": "actual specialist review",
    "changes": "specific revisions or evidence-based reason none needed",
    "captures": ["/actual/private/start.png", "/actual/private/end.png"]
  }],
  "unresolved_material_visual_defects": []
}
```

Include every concept, matching the planned approach. Use distinct real browser captures (at least two per motion concept, one per stillness concept). Test actual reduced-motion preferences for both approaches. Do not use fabricated, duplicated, or artboard-only motion evidence.

## 3d. Creative review of rendered prototypes — before Live (deep)

After development of the local concept prototypes, use Taste, frontend-design and Playwright during `picasso.critique` to open, capture and inspect the actual browser-rendered directions on desktop and mobile. Compare each actual render side by side with its approved-for-prototyping artboard and shortlisted reference captures. Assess whether it carries the intended composition, imagery, distinctive brand idea and functional primary task; identify generic patterns and actual fixes (not simply palette/name/spacing changes). Compare against the strongest visual references and the explicit creative ambition. Look for an observable signature moment; if it is missing, revise composition, imagery, visual narrative or interaction, rather than performing only cosmetic cleanup. Do not use an aggregate rubric score to override a failed creative ambition check. If weak, rework within retry limits before allowing Live. Prefer a genuinely separate read-only reviewer if supported; otherwise do a separate critique pass. The final responsive/interaction QA after Live remains unchanged. Record the required `pre-live-review.json`:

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
    "creative_ambition_check": "specific observed comparison to ambition and strongest visual references",
    "signature_moment_observed": "actual visible/interactive signature and where it occurs",
    "ambition_met": true,
    "changes": "concrete revisions or evidence-based reason none needed",
    "decision": "ready"
  }]
}
```

Include the [experience review extension](EXPERIENCE_CONTRACT.md) on every rendered concept: actual natural localized copy/factual review, primary task discovery, and passing desktop/mobile critical journeys with real browser evidence. Both visual ambition and functional/content quality are mandatory. Include all concepts, distinct actual browser screenshots, no recycled artboard images, no unresolved material visual defects. If no candidate meets the brief, reject/retry or block; do not present superficial concepts just because the runtime works. The validator verifies presence, correspondence and distinct image files, not subjective creative excellence.

## 4. Render real previews and start the real interactive session

A modular HTML/CSS/JS prototype is valid local source. It is not the final delivery or Live Mode by itself. Use a simple existing dev server or local static host, verify the actual routes, then **open** the appropriate browser preview, not just emit file paths or URLs. A working loopback URL in an agent's remote environment is not necessarily reachable from the operator's browser. Verify runtime location and operator access: on a local Mac open the actual localhost app URL in the user's browser; on a remote/cloud host use its supported private forwarded port or preview capability, if available. If absent, tell the operator exactly why, ask for a supported preview environment, or stop until a supported preview is available. Do not use a public tunnel or publish client material without explicit authorization. Do not kill unrelated dev servers, wipe previous prototypes, or delete user files without permission.

Follow the **installed version** of Impeccable's Live reference and actual runtime outputs. Official current integrations are documented at:
- https://impeccable.style/docs/live/
- https://impeccable.style/docs/generate/
- https://github.com/pbakaus/impeccable/blob/main/skill/reference/live.md

Follow [LIVE_SESSION.md](LIVE_SESSION.md) for precise parent-owned foreground polling, browser open, actual event/reply round trip, native recovery and exit evidence. In Codex, invoke `$impeccable live` within the active project's agent session (or `$impeccable generate 3 ...` to compare a named element). The native skill starts the local helper; verify actual runtime, app URL and browser overlay. A static page or running HMR server can work. Current upstream boot uses the approved native executable's `live --allow-missing-context --dev-url --auto-config`; follow its real response and version-specific setup, including local app target and sandbox approvals as needed. Open the **app page**, not helper port, and service the native polling loop in the same foreground Codex session as documented. Do not invent the helper's port, fake controls, or simulate Live with a screenshot gallery. When user selects a section/requests variants, handle the actual event and reply through the native skill; continue polling for further interactions. Keep the session open while the operator compares; use documented status/resume if interrupted. Only close after actual operator choice/exit and perform provider cleanup. Do not snapshot unaccepted temporary variants when the live reference prohibits it. Re-check actual source and responsive behavior after acceptance.

Distinct full-site directions can be prepared as initial local previews; Live is for interactive comparison/refinement of the page and actual choices in the browser, not a magical guarantee of an original art direction. Use appropriate page-wide Steer and targeted generate/live to refine the composition, hierarchy and key sections. Avoid confining design work to one product card. Show and explain how to use the controls, confirm the operator actually has access. The operator must actually see and interact with Live when selected.

At `picasso.live`, keep stage running and actively service native events. Do not send a terminal response merely because a poll yielded. Finish verified only after actual operator exit/finish and native cleanup, using the full [LIVE_SESSION.md evidence extension](LIVE_SESSION.md) in addition to the following base fields:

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

Allowed operator actions are accepted, discarded or finished. Actual event/reply/browser result, parent polling and cleanup evidence are mandatory; a toolbar image or generic poll string cannot prove edit connectivity. Explicitly declined edits require actual native Exit and honest not-tested disclosure. Do not manufacture an operator action. A browser or Live failure blocks the stage; do not mark it limited or verified.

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

Include the [experience review extension](EXPERIENCE_CONTRACT.md) with post-Live substantive copy and desktop/mobile journey regression evidence for every render. Include all actual concept IDs and distinct screenshots. Every render also includes a `critical_views` array matching the declared brief, each object with `view_id`, `desktop_screenshot`, `mobile_screenshot` and `visual_observation`; capture every relevant screen for each concept. The overview preview can reuse its own corresponding critical-view screenshot pair, but different critical views must have different captures. Never certify subjective creativity or provenance from JSON. The runner validates minimum proof structure and prevents silent limited results, not whether an agent's statements are true. If material defects remain, rework or mark blocked. Final design selection is a separate human gate; production cannot start until approved.

## Reduced scope

Picasso refuses limited outcomes and dependency fallback even if an agent supplies a confirmation string. Fix the blocker or record blocked/failed. No placeholder JSON, simulated screenshots, or falsely recorded authorization. Existing runs on an older manifest must start a new run under the changed registry, reusing verified relevant research/prototypes without deleting them.

## Targeted creative retries

When the operator rejects a design as generic or insufficiently expressive, preserve verified research, market context, captures and previous prototypes. Reopen creative direction (or the earliest affected experience/artboard stage) and its descendants; do not restart an adequate discovery sweep solely because the synthesis failed. Reopen references only for a specific evidence or inspiration gap, and extend rather than discard valid captures. Keep the prior artifacts for comparison. Record what changed materially in the creative hypothesis and visible composition. If repeated bounded attempts fail, show the limitation honestly rather than approving the result yourself.

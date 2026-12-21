# Picasso: research, creative proof and real Live Mode

This contract supersedes any older optional-HTML-fallback wording for substantial design work. Deep design selects Live by default; quick design selects Live when the operator requests it (`--feature live`). A quick localized change does not require the entire deep pipeline. Never run Live against the public client website.

## 0. Mandatory specialist execution — NO substitutes

Every dependency selected by the Picasso plan is mandatory, including Emil UI Research, UI/UX Pro Max, Idea Refine, Taste, Anthropic Frontend Design, Impeccable, Web Design Guidelines and Playwright. Optional features only control which extra specialists enter the plan; once selected, they are required. Web search, HTML/CSS, browser captures, hand-written design and self-review are tools, not replacements for these skills.

Run `runner.py prepare RUN_ID picasso` BEFORE any design claims. One-time route-specific prerequisite preparation via the bundled Librarian script stages required dependencies before runtime; runner start is read-only against the dependency store; reuse exact intact approved bundles checked upstream within 24 hours. Resolve every pending review, missing bundle, stale version or external setup; review and authorize exact revisions in a consolidated batch before execution. No `--offline`, no `--fallback`, no limited outcome. An unavailable or unapproved required skill blocks design; tell the operator exactly what must be fixed. Do not generate prototypes while the gate is blocked.

Taste uses the official compact skill directory with required scripts and guides (Node 22+). For native Impeccable use its official complete reviewed distribution, never a partial archive or generic replacement. The bundled Librarian prerequisite script stages the npm package and identifies existing installed skill candidates; the runner never installs it. Inspect and activate only the reviewed version with authorized scope if missing. Provide the actual installed distribution and skill path via `runner.py prepare RUN_ID picasso --external-evidence impeccable=/private/impeccable.json`. Each JSON object contains `repo`, `upstream_commit` (from online prepare), `version` (actual installed exact version or commit), `reviewed: true`, `authorization` (actual operator decision), `verification` (observed installer/runtime and version-check result), `distribution_path` (complete immutable reviewed native installation), and `entrypoint` (its actual SKILL.md). The runner checks skill identity and fingerprints the distribution. The runner remembers verified native evidence for the same project and can reuse an explicitly user-wide approved native distribution under ~/.agents/skills or ~/.codex/skills (registered through the optional bundled maintenance helper register-native --user-wide only after explicit authorization). A reused installation still requires an actual runtime/version and Live readiness check in this host. If the installed release is not the latest reviewed compatible release, resolve it before proceeding; do not infer a release/version from HEAD alone. If a runtime cannot be made available, mark blocked.

Read and apply each selected SKILL.md and necessary references. At each verified Picasso stage supply `--usage /private/stage-usage.json`, an object keyed by **every** selected skill ID. Each value has `entrypoint`, `sha256` exactly as claim returned, `instructions_applied` (specific upstream instruction), `contribution` (what that instruction changed in the output), and `evidence` (actual nonempty file path to its contribution). This is an auditable usage ledger, not proof by itself that the agent actually followed the instructions. Include actual paths/versions and contributions in the operator report. Do not invent usage, approval, runtime status or evidence.

## 1. Research before code — the design evidence gate

Read [ART_DIRECTION.md](ART_DIRECTION.md) to expand a short project brief without imposing a fixed aesthetic. Use existing project context and user priorities, not a fully prescribed operator prompt.

Use actual host search and visual browser. Start with the specific product, market, brand and user task. Search direct competitors, Greek/regional and international design agencies, galleries (Awwwards, A1 Gallery, Godly, Pinterest, Dribbble, Behance, Mobbin), component discovery (21st.dev and alternatives), and unrelated areas such as editorial, architecture, craft, fashion, product storytelling and retail. These are leads, not a whitelist. Follow thumbnails to real sites. Search in relevant languages, broaden or narrow queries based on weak findings, and find actual project examples from designers. Avoid harvesting generic template sites or writing a list of URLs without opening the real screens.

Record actual screenshot and precise treatment of image framing, composition, editorial grid, discovery patterns, typography, navigation, scroll or interactions. For each, answer: what is distinctive; how would it improve this business; what should we avoid copying? Include evidence about actual products, authenticity and conversion. Find at least 3 direct competitor domains and 3 unrelated visual domains across at least two sectors, six distinct captured images; counts alone do not prove good references. Continue targeted exploration if you cannot identify genuinely transferable design ideas. A competitor's visual weakness is useful negative evidence, not an aesthetic model.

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

Before implementation produce a reference-to-decision matrix and 2–3 genuinely different visual concepts. Each has a brand-specific original creative idea, actual commercial/user fit and tradeoffs. At least three distinct recorded visual source IDs per concept; draw from direct competitors and unrelated sectors. Explain the individual observed principle and how you transform it—a collage or near-copy does not count. Compare the concepts on hero structure, page narrative/sequence, product discovery, imagery/art direction, typographic rhythm and signature interaction. At least three structural axes must differ and the hero structure or narrative must change; swapping fonts, names, imagery or accent colors on an identical layout is not a new direction.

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

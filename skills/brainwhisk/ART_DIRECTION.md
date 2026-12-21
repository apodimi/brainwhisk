# Picasso — autonomous art direction from a short brief

This playbook is mandatory for substantial new design and redesign. It defines a method, **not an aesthetic**. Never impose a preset palette, typography, visual genre, cultural motif, layout or brand personality on unrelated businesses. The operator's brief, existing identity, audience, use cases and research determine the direction. Read DESIGN_GATES.md for executable evidence, strict dependencies, native Live and approval.

## 1. Short input; complete brief owned by the Director

Expect a normal request such as: “Design an e-shop for this business. Existing URL: [URL]. Aesthetic: [optional adjectives]. Design only.” The operator does not have to repeat this workflow, choose fonts, prescribe a mood board, name research sources, enumerate all standard page types or tell you to avoid AI slop.

Inspect accessible project inputs and the actual existing site, including visual assets, current flows, language, content, audience, market, brand and constraints. Use prior approved discovery if present. If none exists and market/SEO discovery is requested or valuable for a new business design, Ringleader selects the studio route (Sherlock → Picasso → design approval); direct Picasso can do targeted contextual discovery and does not silently launch unrelated phases.

Extract objective, audience, primary tasks, actual brand identity/assets, explicit style preferences and references, scope, required screens and responsive states, language, conversion goals and constraints. Recover what is available rather than asking the operator for it again. Distinguish:
- fixed requirements and approved identity;
- preferences (including adjectives and visual references);
- hypotheses and reversible design decisions;
- genuine unknowns that block progress.

Infer safe reversible decisions, label assumptions, and ask only blocking questions (assets/access, legal/commercial claims, conflicting requirements, irreversible decisions). Never invent brand history, products, prices, certifications, reviews or other customer-facing claims. Missing facts may be clearly identified as provisional, not marketed as fact. Never turn a preference expressed for one client into a universal aesthetic or hard-code a particular customer in the shared skill.

For deep design record the resolved brief in the art-directions artifact (see DESIGN_GATES.md), including chosen style intent, its origin, brand assets/constraints, primary task and representative critical views. The goal is to deliver design judgment, not a long prompt back to the operator.

## 2. Research with curiosity rather than collecting links

1. Investigate actual business, customers, context, competitors, content, product/brand assets and commercial flows. Use Sherlock's evidence when applicable; real SEO intent can inform content hierarchy and navigation, not dictate visuals.
2. Run independent, narrow read-only visual research workstreams when native subagents are available: direct competitors and local market; high-quality design/agency and cross-industry inspiration; independently inspect useful component/interaction references when needed. Parent owns synthesis and can work sequentially when delegation is unavailable.
3. Search fresh across real websites, design galleries, agencies, editorial examples, component libraries, relevant branding/packaging, hospitality, product design, fashion, architecture or another appropriate sector. Use languages and sources fitted to the audience; go beyond the initial galleries and template catalogs. Search Awwwards, Behance, Dribbble, Pinterest, 21st.dev, Mobbin, Godly and other alternatives as useful leads, not as the only sources. Follow leads to actual visually inspectable work. Do not equate discovered images or search snippets with visited sites.
4. For each actual visual source capture relevant screenshots, source URL and observed element. Extract compositions, spacing, hierarchy, visual storytelling, product presentation, typography, photography, discovery and interactions separately. Record what works, where it could fit, how to transform it into an original idea, and what to reject. Critique direct competitors as well as inspiring sites; a weak reference can clarify what not to do.
5. Produce a reference-to-decision matrix and compact mood/visual evidence board accessible to the operator. Cite actual URLs, not invented screenshots or unnamed galleries. Never appropriate protected assets or recreate a visually indistinguishable site. Use authorized brand assets, appropriate real imagery from public/licensed sources or generated original imagery where allowed. Label provisional imagery; never pass generic AI art off as actual client products/location/staff.

## 3. Art direction before components

Use the approved idea-refine and Taste instructions to develop normally three distinct concepts for a substantial open-ended brief (two when a third would not be a meaningful alternative or the operator narrows scope). All must satisfy the brief and business purpose; they need not share one composition. Vary at least three structural axes and hero composition or page narrative. Separate creative difference from color/font swaps.

A concept specifies a coherent visual hypothesis, a memorable original brand-specific idea, first-screen message and next action, page rhythm, navigation, product/content discovery, imagery/art direction, typographic hierarchy (including actual script/language support), content density, purposeful interaction and component states. Explain the specific transferable principles from at least three independent observed sources and their transformation. Each direction has user/brand fit, tradeoffs and a recommendation. Reject cliché or irrelevant visual language before building.

Choose the actual visual system from the brief and research: typography, spacing, grid, color roles, photography, iconography, motion, hierarchy and copy tone. Do not default to any universal aesthetic, framework, effects or component vendor. Treat the user's favorable references as preferences and transferable principles, never instructions to clone. A style such as “elegant,” “playful,” “traditional,” “minimal,” “bold,” or “industrial” has different meanings for different businesses; explore them using concrete references instead of selecting a hardcoded preset. When no style is named, derive a creative direction from brand, evidence and audience; no need to ask the operator for font names or palette codes.

## 4. Adapt required screens and states to the actual product

Determine the least sufficient but representative screen/task set before prototyping. For substantial commerce, normally include home, category/catalog, product detail, search/filter/sort as appropriate, mobile navigation, usable cart/cart drawer, and appropriate checkout entry/flow if within scope. Include brand story, trust and customer service details where supported. Preserve authentic product facts, image quality, price/availability clarity, variant selection, quantities, size/weight and purchase actions **when applicable and verified**. Do not invent product data or fake payments. Simulate only local prototype actions and indicate that they are not production transactions. For other project types select their true critical screens (booking, lead/contact, content, account, dashboard, forms or other task), not these commerce defaults.

Design navigation, user journey, visual hierarchy and responsive behavior together. Ensure primary actions are easy to find and complete; cover relevant empty, busy, error, disabled, focus and success states. On mobile recompose intelligently instead of shrinking desktop. Design for the actual language and content length; test characters, accents, realistic titles and text. Consider accessibility, contrast, keyboard focus, touch targets and reduced motion from the beginning. Avoid forced animation or gratuitous effects; keep interactions purposeful and implementation feasible.

## 5. Build, critique and demonstrate

Follow the mandatory online specialist workflow and reference/creative gates. No HTML/CSS before actual research and concepts. Use Anthropic Frontend Design on the selected variants; use appropriately modular HTML/CSS/JS or existing minimal stack, keep assets/tokens clear, don't touch production, preserve unrelated work. Use optional component libraries only after direction; compare candidates or implement the principle simply. Don't inflate the supplied brief into speculative features.

Review actual rendered alternatives, not only code. Use Impeccable critique and actual installed Live (mandatory for deep), not a screenshot gallery sold as Live. Run Playwright/browser QA at desktop, representative tablet and mobile widths; demonstrate the relevant task paths, e.g. catalog finding → product → add to cart for commerce. Verify actual states and interactions, not fake successes. Stage/serve operator-accessible previews. Inspect each concept at key views rather than judging only the homepage's first fold; present a clear comparison, actual reference board, recommendation and concrete tradeoffs. See DESIGN_GATES.md for screenshot and Live evidence.

## 6. Anti-generic quality review

Use an independent visual review where available. For every candidate ask:
- Is it immediately clear what this business offers and what to do next?
- Could the same design be used by any other brand merely by swapping logo, copy and photos? If yes, redesign the composition and signature idea.
- Is the type scale, spacing, alignment, image art direction and section rhythm deliberate, with a coherent system? Is localized typography excellent?
- Is there purposeful hierarchy rather than a default centered hero, repeated icon tiles, automatic card grids, unnecessary badges, pointless gradients, boilerplate copy and excessive ornamental effects?
- Does the memorable visual idea serve the user's task and brand rather than harm navigation, reading, accessibility or performance?
- Are actual photographs/content and accurate business information used, not fake products, testimonials and unsupported claims?
- Are all critical screens and responsive states cohesive rather than treating one product card or one viewport as the design?
- Is this distinct from the original visual references rather than a copied collage?

No visual convention is categorically forbidden when justified. If generic, reject it and revisit references and composition; don't merely rename concepts or recolor the same template. Resolve material defects before approval. Capture actual comparison evidence, document what improved and suggest the best concept without requiring design expertise from the operator. On rejected aesthetics ask only what is needed to clarify feedback and iterate with new sources. Save preference signals project-locally; cross-project reuse requires explicit permission for generalized non-confidential preferences. Never embed a client's style, site or images in the public skill.

Stop design-only work at operator selection and a clean handoff, not production development. A finished prototype is not authority to build, publish or charge. The user should not need to specify this procedure on every request.

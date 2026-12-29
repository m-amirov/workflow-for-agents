---
name: design-identity
description: >-
  Prevent generic, repetitive AI design and reuse of a single theme across independent
  products. Use before new product UI, major redesign or visual art-direction work;
  compare task-specific composition, typography, palette, rhythm and interaction
  against prior product identities without changing approved designs.
---

# Product-Specific Design Identity

Do not activate for unrelated backend or technical changes, small corrections, or mechanical maintenance. Project instructions and existing DESIGN.md remain authoritative. Do not redesign frozen or unrelated projects.

1. Establish audience, actual operation, platform and product domain. Look at real relevant reference products; differentiate donors of interaction structure and visual expression. Never treat a generic template or a palette change as a new direction.
2. For a new independent product, propose 2–3 materially different visual directions for the same real scenario. Distinguish seven axes: structure/navigation, typographic voice, palette, density/rhythm, forms/surfaces, imagery/material and motion/feedback. Keep native platform affordances, accessibility and existing product authority.
3. If an owner-authorized local Design Base is configured, run the bundled [read-only bridge](scripts/design_base.py) with Python: `python scripts/design_base.py` from this Skill directory, then `python scripts/design_base.py --candidate <project-fingerprint.json>`. It verifies the pinned checkout and compares manually classified axes. The connection is local, never automatically fetched. If missing, dirty, outdated or inaccessible, record NOT_CONFIGURED/BLOCKED/NOT_RUN; continue bounded manual reference research, do not claim a cross-project match check.
4. Save the selected direction and design decisions in the project's existing DESIGN.md; an illustrative candidate JSON can be prepared from [template](references/fingerprint.json). For a public project avoid embedding private prior identities or raw report content. A review warning is evidence for visual comparison, not a blocking score by itself. Look at actual approved designs locally if authorized, not copied into the working repository. Different designs should not be made by random recoloring.
5. Check the real renders and interactions with the relevant platform-specific visual QA, including long localized labels, focus, touch, errors, reduced motion and accessibility. Explain remaining overlap and justified shared conventions. Never count heuristic NO_FLAG as visual or release PASS.

Never copy private screenshots, account data, paths, private fingerprint contents or secrets into public repositories or CI artifacts. Never execute scripts from external design sources. The bridge returns only counts, matched axis names and status. No project/global config writes, no automatic installs or publication.

Related: [design rules](../../../rules/design.md), [interface design playbook](../../../playbooks/interface-design.md).

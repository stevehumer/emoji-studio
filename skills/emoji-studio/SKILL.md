---
name: emoji-studio
description: Build, refine or audit a custom Slack reaction pack in an Emoji Studio checkout. Use for artwork continuity, side-by-side votes and verified packaging of a recurring character.
---

# Emoji Studio

Locate the checkout containing studio.py and engine/review.py. Use the project's Python environment. Consult AGENTS.md and the applicable project guides. If the user only wants to package finished transparent PNGs, offer quick-pack/index.html.

- Resume with `python studio.py list` and `python studio.py resume PREFIX REACTION`. Read the latest selections, reference and pose peer before proposing changes. Private projects live outside Git. Use a fresh prefix for each new character.
- For new art use docs/Playbook.md. Test a friendly face, a contrasting expression and a tricky prop before scaling up. Keep a clean illustrated reference. Use the user's chosen image workflow or provide a prompt and accept their artwork.
- Mark each new 128 px proof afresh using docs/Review.md and docs/Anatomy.md. Check the source, then 16, 20, 24, 32 and 128 on both backgrounds. Compare the closest pair without titles. Record likeness, meaning, grip, occlusion, cue bounds and exceptions. A technical pass cannot decide a visual tie.
- For a pack ballot use `python studio.py recommend PREFIX PROOF_ID --why "Reason"` for each reviewed choice, then `python studio.py dashboard PREFIX --out PRIVATE_PATH.html`. Use a fresh private file. It includes review notes. Keep recommendations, user votes and actual approvals distinct.
- After explicit choices, set the anchor before other approvals. Recheck changed context. Before authorized export run doctor and compare the full set. Verify both archives and the offline gallery. Keep private reports and recipient files separate.

Use `python studio.py demo FRESH_PREFIX` for a fictional rehearsal. Never use a personal project as a public example.

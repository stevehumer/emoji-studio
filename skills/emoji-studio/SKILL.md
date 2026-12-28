---
name: emoji-studio
description: Create, refine or audit custom Slack emoji packs with a recurring character. Use for likeness, pose and prop checks, reaction-size comparisons, private ballots and approved exports.
---

# Emoji Studio

Use the user's Studio checkout or the bundled `studio/` beside this file. If present, consult `references/local.md` for this machine's project locations. Keep the existing private project in its original home. Use one writer. Read its AGENTS.md. Use the app's Python environment with Pillow and NumPy. Setup is in README.md. For packaging finished PNGs only, offer quick-pack/index.html.

- **Resume** with `python studio.py list` and `python studio.py resume PREFIX REACTION`. Check the project, anchor, alternate, pose peer, winner and outstanding questions. If the expected project is missing, check EMOJI_STUDIO_HOME and the user's workspace before creating anything. Check CLI help on older versions. Keep portraits, paths and handoffs private.
- **Start** a fresh prefix for each new character. Follow docs/Playbook.md. One clear reference can start a portrait. Use `view`, `photo` and `trait` as described in docs/Identity.md when available. Separate confirmed, inferred, uncertain and ask. Angle is the nose direction on screen. Treat a render as pose guidance. Request another view only if it would change a decision. Use a chosen image tool or prepare a prompt for the artist. Try a friendly anchor, a quiet expression and a tricky prop before scaling up.
- **Review** each proof afresh with docs/Review.md and docs/Anatomy.md. Judge identity and meaning separately. Trace anatomical side, wrist, thumb, grip, occlusion and the exact working surface. Check the source, then 16, 20, 24, 32 and 128 on both themes. Hide labels for the closest pair. Record actual observations, cue bounds and missing evidence. If you only have a description, report the limits of the review. Technical checks cannot decide a visual tie.
- **Compare** a targeted change against the clean winner. Use `ballot` or `recommend PREFIX PROOF_ID --why "Reason"` and `dashboard PREFIX --out PRIVATE_PATH.html` after Keep reviews. Use a new private file. Preserve prior choices. Recommendations and votes do not authorize approval or release.
- **Finish** only the requested steps. After explicit choices, set the anchor before other approvals. Recheck changed context. Before authorized export run doctor and compare the set. Verify both archives and the offline gallery. Separate private reports from recipient files. Never upload or send without authorization.

Rehearse with `python studio.py demo FRESH_PREFIX` in a temporary home using fictional Pip. Keep evaluation prompts and candidate data separate from the answer key.

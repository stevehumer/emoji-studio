# Emoji Studio agent guide

Read README.md, docs/Getting-started.md and docs/Playbook.md. Use docs/Review.md and docs/Anatomy.md when reviewing drawings. The browser and CLI use the same local data. Use a single writer at a time.

- Run `python studio.py list` and `python studio.py resume PREFIX REACTION` for existing work. The nonpublic workspace lives outside the checkout by default. Never add local projects, handoffs, portraits, exports, votes or real examples to Git or public issues.
- Check the requested prefix, primary portrait, approved illustrated anchor and relevant peer. Keep the person's character, clothing and palette distinct. A study for a second expression can be another version under the primary reaction. With permission use `alternate` to designate it without replacing the winner.
- Use an available image-generation or illustration tool for art. The app manages art supplied to it. Start with one expression and show two or three versions. Wait for a choice before multiplying poses. If no image tool is available, give the user a prompt and continue with any provided art.
- Use `plan` to add a reaction. For refinements add another version under the same name. Preserve the previous winner. Record fresh proof coordinates and cue bounds, hand and prop evidence, identity, and the observed label-free read. Treat missing landmarks as unknown. Use only the subject's own anchors and peers.
- Review the source and 128, 32, 24, 20 and 16 px previews on both light and dark. Test the intended reply and the likeness independently. Record any tradeoffs and suggested changes. Use `ballot` for a comparison and wait for the user's selection. Keep recommendations, approvals and releases distinct.
- Before an authorized release run `doctor`, inspect the board, compare nearby pairs, and check that prior winners stayed unchanged. After export verify the ZIPs and gallery. Give the user the local package paths. Do not send the pack to recipients or upload it without authorization.
- During development run `python -m unittest discover -s tests -v` with temporary projects and the supplied synthetic examples. Never use real user projects for tests.

For a multi-reaction review use `recommend PREFIX PROOF_ID --why "Reason"` after each Keep review, then `dashboard PREFIX --out PRIVATE_PATH.html`. Keep reports private. The fictional Pip project can be rehearsed with `demo FRESH_PREFIX`. See docs/Pip.md for sample decisions and limitations. Its Happy A study reference is provisional. Votes do not change the project.

Use docs/Identity.md for identity notes and angle tags. Distinguish verified traits from working guesses. Check the target direction on screen. Keep rendered references secondary to the approved art. For skill behavior tests, run the blind cases described in evals/README.md separately from CI.

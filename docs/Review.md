# How to evaluate a new character

## Identity and variety

Write down four to six traits you can actually see. Consider the hair silhouette, eye spacing, eyebrow arc, cheek shape, smile asymmetry, glasses or favorite clothing. Agree on a repeatable palette, crop, line weight, shading and a short description of the character. Avoid generic symmetry. Do not force stubble, hair, a particular complexion or a button-down shirt on a different person.

A useful small pack has a greeting, appreciation, agreement, a laugh, an expressive reaction and a personal joke. For a holiday pack, try passing a wrapped present, warming up with a mug, an excited surprise or falling asleep. Choose details meaningful to this person. Include only what fits the reaction at 20 px.

For an anchor, ask for one clear, gently smiling, near-front head and shoulders, visible eyes and jaw, no large prop. Try a portrait treatment and a slightly more stylized interpretation. Compare with the photo before choosing. For each later request name the single intended emotion, the gesture and actual point of contact, plus the features to preserve. Whenever possible return to the clean anchor to avoid introducing noise by repeatedly editing an edit.

## Measurements

Marks use 128 × 128 proof coordinates, origin top left, x rightward and y downward. Face sides are viewer-relative. Arm sides are anatomical. Work in the raw crop first. Align eyes for a second view. Alignment removes roll and scale only. It cannot reconstruct a turn or infer hidden features.

* The first nine anchor keys are crown, chin, eyeL, eyeR, nose, lipL, lipR, cheekL, cheekR. Use the same central head axis, the midpoint under the nose and the cheek edges at mouth height. Use pupil centers for front-facing eyes. Mark lids or skip eyes if necessary in other poses and note what you used.
* Optional keys are hairline, jawL, jawR, neckL, neckR, button, vee, closed, skin, hair and fabric. Mark the open neckband button, bottom of the opening and first fastened placket button. Exclude collar-tip and cuff buttons. Check fabric folds, seams, spacing along the actual placket, partial pearls, sleeve roll, and whether the crop or hand should hide the next button. Omit irrelevant garment fields.
* Values in marks are two-number arrays. Set pose to front, turn, covered, action or expression. Only front compares frontal geometry. Check the rest against a matching pose manually. For example, a downward gaze can show more crown. Accept a turn when the nose, cheek and mouth shift together. Check brow shape, gaze, ear joins, jaw contour, cheek and neck shadows and tooth detail at full size.
* Head length H is crown to chin. Eye spacing E is the measured eye-center distance. Widths, hair height and button gap are fractions of H. Opening is vertical drop divided by H. Mouth offsets project lip midpoint relative to the nose and cheeks onto the eye axis, divided by E. Color is median opaque RGB in a five-pixel-square sample compared with the approved illustrated anchor in Lab using CIE76. Sample adjacent patches if lighting may explain a warning.

## How to read the audit

A hold blocks approval or export. An inspection asks for judgment and a written exception or a revision. No flag means only the supplied comparisons passed. An omitted mark leaves a measurement unavailable. The checker cannot verify a likeness, gesture, hidden landmark, side or source-to-proof pairing by itself. Approve only after looking.

Default front-view triggers compare against this person's anchor. They are illustration heuristics. Review relative changes over 8% for head size, 10% for eye spacing or cheek width, 13% for jaw width, 15% for neck width and 18% for button gap. Review absolute differences over six pixels in eye row, 0.04 H in hair height, 0.02 H in opening, 0.07 E in mouth versus nose and 0.10 E in mouth versus cheeks. Color thresholds are 6 for skin or hair and 5 for clothing. Color checks only run when both samples exist. A geometric delta in the report is a fraction, except eye row in pixels.

## Final review

Compare all approved reactions on both backgrounds, without labels. Check simultaneous size, visual balance, edge clearance, effects, silhouette, color, hands and prop ownership. Read each as a reply to a realistic message. The pair report orders mean absolute RGB distances for every selected pair within each background and size. A smaller number suggests a useful visual comparison. It does not establish meaning. One reviewer should be identified as such.

Record any tradeoff and decide keep, revise or retire. Prefer keeping the original when further edits lose character. Audit again after revisions. Keep the private audit and manifest with the release and share only intended artwork.

## Expression and pose comparisons

Only front portraits use the original frontal test. Every pose now also gets a separate comparison using visible cheek width and the eye line. Inspect changes over 12% in cheek span or eye spacing relative to cheeks, 15% in mouth span relative to cheeks, 13% in jaw width or nose-to-chin depth relative to cheeks, and 0.07 eye spans for projected mouth offset. These are inspection triggers. Missing points stay unmeasured. The alternate columns compare available ratios against the chosen expression study. Color, pose and face flags prompt specific review. A cap or a covered contour is a reason to document a limitation.

The reaction plan describes the intended reply, cue, intensity and optional peer. Each new review is bound to the proof, anchor, plan and pose peer. Save again after a plan or reference change. Existing approvals survive adding a supplemental expression reference. Do not edit a winner to make a variant. Import another version and re-mark it.

For a keep recommendation, record identity and observed small-size meaning, then mark a cue rectangle or explain a diffuse cue. Document an unusually small cue. Revising reopens that version. Only promote after the user’s selection. [Review sequence](Playbook.md)

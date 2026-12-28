# Learn the review process with Pip

Pip is a fictional red panda. This study includes 12 reactions, two drawings of each, the source PNGs, the exact Slack proofs and one reviewer's observations. The pairings illustrate decisions that also come up when drawing people.

## Take a first look

Start [Full Studio](../README.md#start-the-app), click **Try Pip**, and use a fresh project name. The import takes a few seconds. Choose **Review dashboard**. You can close this tab without affecting the project.

1. Switch to **Blind review**. At 16 px, think of a reply for each drawing before revealing its name. Record your first impression. Switch back to see the intended replies.
2. Open **See the whole set**. Change sizes and check the two backgrounds. Try **Closest pairs**. At 16 px look at Wave and Idea. Can you distinguish the pad of a raised paw from the bulb? Change to 20 px and look at Thanks and Yes on dark tiles.
3. Open a portrait. Switch the background. Select **Landmarks & cue** to see the measured proof, even when the original has different framing. Blue points are hand-placed. The rectangle measures one cue. Under **Measurements & review**, compare the numbers with the visual explanation.
4. Vote for a version or click your vote again to leave it open. Use **Copy votes** to take the text to a collaborator. If clipboard access is blocked, use **Show results** and copy manually. This page is a snapshot. Reopen it after changing the project. Votes and comments can persist in the current browser. Clear the ballot on a shared device.
5. Back in Studio, choose the Happy version you want. For an alternative, review it and save a Keep decision first. Use **Set anchor**. Then check and approve each choice individually. If you change the anchor, review the other choices against it again. A ballot, a recommendation, and an approval are three different records. Only approved artwork can go into a Full Studio export.

## Compare with the published set

The practice project starts with open choices so you can run your own review. The [published pack](https://github.com/stevehumer/emoji-studio/releases/download/v1.1.0/Pip-12-Share.zip) uses Happy A as its anchor. The [approved versions](../examples/pip/approved.json) pin each source and Slack proof separately from the reviewer recommendations.

| A | B |
| --- | --- |
| Happy, Thanks, Wave, Yes, Idea, This Is Fine, Snooze | Coffee, Laugh, Thinking, Oops, Popcorn |

## How the study was marked

Use [Happy A](../examples/pip/happy-a.png) for the initial comparison. The original four designs from the Quick Pack examples are reframed as A in the first four pairs. Their new proof coordinates differ from the single-reaction tutorial. All remaining drawings were made from the same character reference. These comparisons are design alternatives, not controlled experiments.

- Mark the top tuft, chin, pupil centers or shut lids, dark nose, mouth corners and cheeks at mouth height. Closed lids only approximate the eye line. Omit the hidden chin behind a mug. Use the coat, blush and hoodie for hair, skin and fabric samples. Never carry these color targets into someone else's character.
- Trace paw to sleeve and paw to object. These are mitten paws with no human finger joints. Each visible side has a written exclusion for the missing joints. A human thumb needs its own [anatomy evidence](Anatomy.md).
- A **hold** requires action. **Inspect** highlights specific differences such as color or a small cue. **Pose check** covers partial or non-frontal views. Neither label assigns a grade. The review tab retains every raw flag. The dashboard counts versions with specific checks once each.
- Pixel differences rank images that deserve a second look. They cannot tell you what a person thinks a reaction means. Ask another reviewer for an independent read when possible.

## Four decisions to practice

| Compare | What to look for | Why the recommendation could change |
| --- | --- | --- |
| Yes A and B | Loose green check versus a badge | A uses more pixels for the tick. B adds contrast with white, but the disk can dominate at 16 px. |
| Oops A and B | Nervous teeth versus a facepalm | A shows more face. B hides an eye yet communicates a mistake with its whole silhouette. |
| Coffee and This Is Fine | Two yellow cups | Half lids, a flat mouth and flames make the second one ironic. A slightly smaller face earns space for the fire. |
| Thanks A and B | Heart point, paw grip and eye contact | One measured patch on A falls in sleeve shadow. Check nearby fabric before changing its color. B works well for a hug. |

Open the [study record](../examples/pip/study.json) for every mark, rationale, observation and source/proof checksum. The checksums bind this particular artwork to the study. A replacement needs new marks and another review.

## Run it from the terminal

Use the virtual environment's Python. Change into the repository root. Choose a fresh private output path.

```sh
python studio.py demo pip-study
python studio.py audit pip-study
python studio.py dashboard pip-study --out ../pip-ballot.html
python studio.py serve
```

The demonstration starts with zero approvals. The **doctor** command will report open selections until you make them. Reopen an existing study in the project menu. Running **demo** again with the same name stops without replacing the project.

For your own reviewed candidate use `python studio.py recommend PREFIX PROOF_ID --why "The check stays clear at 16 px"`. A changed review clears its recommendation. If a new plan or reference makes the evidence stale, recheck before recommending again.

The offline dashboard contains proofs and review notes. Use `--sources` only when you also want original artwork embedded. The live dashboard reads sources locally. Keep private dashboards outside the repository. Use the single-reaction [ballot](Getting-started.md#later-sessions) for a smaller comparison without internal measurements. Use Share for recipients.

## Troubleshooting

- **No demo button in Quick Pack** — The four original PNGs work in the raw checkout and the v1.0 release. Use the [v1.1 download](https://github.com/stevehumer/emoji-studio/releases/download/v1.1.0/Quick-Pack.zip) or build it with `python tools/build_quick_pack.py`. Unzip it to try the approved set in one click.
- **Empty or stale ballot** — Save changes in Studio first. Regenerate the file at a new path or reopen the live dashboard. Local browser storage varies with the browser, file location and server port.
- **An image is missing** — Re-extract the whole download. In Full Studio, work from the source checkout with the examples folder intact. Never substitute a different PNG for a proof with saved coordinates.
- **A version can’t be approved** — Check the reaction plan, identity and small read, cue box or exception, arm declarations and any holds. A study reference can guide checks while an actual anchor is still pending.

# A first pack with Pip

Use the repository root after completing the [Python setup](../README.md#start-the-app). Use the virtual environment's Python executable for each command. The examples below assume that environment is active.

## With the browser

1. Run `python studio.py serve`. Create a friend named `pip` with `examples/happy.png` as the reference. Replace the starter list with just `happy`.
2. Open the reaction plan. Use “Great news” as the meaning, “open smile” as the cue, and level 0. Save the plan.
3. Add `examples/happy.png` as the illustrated version. The app uses an existing 128 px proof directly. For larger artwork the browser will make a proof and, when possible, a 512 px preview. A custom proof needs its own matching preview.
4. Set the first nine markers on the portrait. Start at the middle of the crown, then the chin. Follow the marker names. Face left and right are from your point of view. See [happy.json](../examples/happy.json) for example coordinates.
5. Choose Front portrait and Neither visible. Describe the distinctive features and the small-size read. Click **Mark cue on portrait**, then two opposite corners around the grin. The grin is small, so note how the eyes and cheeks help. Select Keep and **Save & audit**.
6. Click **Set anchor**. Inspect the board, then **Export winners**. Use Share to get the gallery and one PNG. Add another reaction whenever you like.

## With the CLI

This is an alternative using a different prefix. Run it once on a fresh project. The next command after `add` needs the proof ID it prints.

```sh
python studio.py new pip-demo examples/happy.png --reactions happy --brief "Red panda in a mint hoodie"
python studio.py plan pip-demo happy --meaning "Great news" --cue "Open smile" --level 0
python studio.py add pip-demo happy examples/happy.png examples/happy.png
```

Replace PROOF_ID with the full ID in both commands.

```sh
python studio.py mark pip-demo PROOF_ID examples/happy.json
python studio.py approve pip-demo PROOF_ID --anchor
python studio.py doctor pip-demo
python studio.py export pip-demo
```

The command prints the release folder. Open its `Packages` directory for the gallery and both archives. The private reports in the parent folder belong to the creator.

## Later sessions

```sh
python studio.py list
python studio.py resume pip-demo thanks
python studio.py plan pip-demo thanks --meaning "I appreciate that" --cue "Big heart" --level 2 --peer happy
python studio.py add pip-demo thanks examples/thanks.png examples/thanks.png
```

Use a fresh review for this drawing. The heart changes the expression and hides the collar. Describe how the paws wrap the edges. If the paws lack human finger anatomy, explain which measurements are inapplicable and where the paws touch the prop. See [Anatomy](Anatomy.md). Never paste coordinates from another drawing.

For two or more imported versions, a ballot lets a friend compare and copy a vote. Use the version numbers shown in the app. Use a new output filename each time.

```sh
python studio.py ballot pip-demo thanks 1 2 --pick 2 --why "The larger heart reads better." --out vote.html
```

The ballot includes the candidate artwork and your explanation. It never applies a vote. Use `approve` without `--anchor` after the choice is confirmed. Use `python studio.py --help` for more commands.

# Contributing

Use a fictional example and describe the expected and actual behavior. Please keep portraits, local project records, absolute paths and private archives out of issues and pull requests.

For Python changes install the [dependencies](README.md#start-the-app) and run `python -m unittest discover -s tests -v`. For manual testing, point `EMOJI_STUDIO_HOME` to a fresh directory and try the [Pip walkthrough](docs/Getting-started.md).

For Quick Pack changes, disconnect from the network, open `quick-pack/index.html`, import the four example PNGs, try duplicate names, switch backgrounds and hide the names. Check the 16 px preview on a narrow screen. Download the archive, extract it, and check that its four transparent PNGs and gallery work offline. Quick Pack uses only local files and browser APIs. Keep that property intact.

To build the standalone download, run `python tools/build_quick_pack.py` in a directory without an existing Quick-Pack.zip. It uses the Python standard library.

For the dashboard, use [the fictional pack](docs/Pip.md) in a fresh temporary home. Check names hidden at 16 px, light and dark backgrounds, click-through to source and proof overlays, filter counts, vote replacement, notes after reload, clipboard fallback and a narrow mobile viewport. Run the same checks on the CLI snapshot with the server stopped. Verify that a new project starts with zero approvals.

The Quick Pack builder embeds the 12 approved Pip proofs in the HTML. Extract the ZIP and try the sample button while offline. Confirm that it cannot merge a demo into an existing pack. Check the extracted gallery before distributing a new release.

Run [agent review scenarios](evals/README.md) separately from the software tests. Keep answer sheets and local notes outside the checkout. Run `python tools/skill.py build` to produce a fresh, verified skill ZIP. Check the fixed public file list in that script whenever a runtime dependency changes.

# Contributing

Use a fictional example and describe the expected and actual behavior. Please keep portraits, local project records, absolute paths and private archives out of issues and pull requests.

For Python changes install the [dependencies](README.md#start-the-app) and run `python -m unittest discover -s tests -v`. For manual testing, point `EMOJI_STUDIO_HOME` to a fresh directory and try the [Pip walkthrough](docs/Getting-started.md).

For Quick Pack changes, disconnect from the network, open `quick-pack/index.html`, import the four example PNGs, try duplicate names, switch backgrounds and hide the names. Check the 16 px preview on a narrow screen. Download the archive, extract it, and check that its four transparent PNGs and gallery work offline. Quick Pack uses only local files and browser APIs. Keep that property intact.

To build the standalone download, run `python tools/build_quick_pack.py` in a directory without an existing Quick-Pack.zip. It uses the Python standard library.

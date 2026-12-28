# Emoji Studio

Make a Slack emoji pack your friends will recognize. Compare drawings at reaction size, vote on favorites and share a ZIP with an offline gallery.

**[Download Quick Pack v1.2](https://github.com/stevehumer/emoji-studio/releases/download/v1.2.0/Quick-Pack.zip)** · [Full studio setup](#full-studio) · [Agent guide](AGENTS.md) · [Design playbook](docs/Playbook.md)

| What do you have? | Start here |
| --- | --- |
| Finished PNGs | [Quick Pack](#quick-pack) runs offline in a browser. |
| A character you want to develop | [Full Studio](#full-studio) keeps your references, versions and approvals. |
| No artwork yet | [Try Pip](docs/Pip.md) and compare 12 pairs before starting your own. |
| A coding agent | [Agent workflow](#working-with-an-agent) and [install for Codex or Claude Code](docs/Skill.md) |

![Pip comparison showing the audit summary, both backgrounds and the first vote](docs/review.png)

**Want just the emoji?** [Get the approved Pip pack](https://github.com/stevehumer/emoji-studio/releases/download/v1.2.0/Pip-12-Share.zip) with 12 Slack PNGs and an offline gallery.

**Try a review.** Select **Try Pip** in Full Studio and open **Review dashboard**. Hide the labels, switch to 16 px and decide whether a paw, a bulb or a coffee cup tells the story. Click any portrait to check the source against the anchor. The dashboard shows both the measurements and the reviewer’s reasoning.

## Quick Pack

Already have PNGs? This runs offline in your browser. No account, Python, agent or API key required.

1. Unzip the download and open **Quick Pack.html**. From a source checkout, open `quick-pack/index.html`.
2. Drop in transparent PNGs or select **Try Pip’s 12 reactions** in the download. In the source checkout, try the four PNGs in `examples`.
3. Add an optional prefix like `pip`. Edit names under each tile. Check them at 16 and 20 px, hide the labels, and try dark tiles.
4. Download the ZIP. It holds one 128 × 128 PNG per reaction and an offline `Index.html` gallery. Extract the ZIP before opening the gallery. Use the PNGs for custom emoji and the filenames without extensions as their names.

Quick Pack handles up to 100 static images per pack. It fits the art inside a square, preserves transparency, and re-encodes the pixels. Refreshing the tab clears your work. Keep your original artwork separately.

![Quick Pack preview with four red panda reactions](docs/preview.png)

## Full Studio

For a recurring character, the local Python app keeps references, candidates, approvals and previous releases. You can use the web interface yourself or let a coding agent operate the same projects through the CLI.

**Bring your own artwork.** The app can help write an art prompt and compare results. Draw the illustrations yourself or use an image tool of your choice. Studio has no built-in image service.

### Start the app

Download and extract the [source](https://github.com/stevehumer/emoji-studio/archive/refs/heads/main.zip), or clone this repository. Open a terminal in the extracted folder. Use a recent Python 3 such as 3.12.

On macOS or Linux, run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python studio.py serve
```

On Windows PowerShell, run

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe studio.py serve
```

The app opens in your browser. Keep the terminal open and stop it with Ctrl+C. Pass `--no-open` to print the local address instead. On a Mac you can use `Start Emoji Studio.command` after setup.

### Rehearse with Pip

Choose **Try Pip** to load 24 drawings into a fresh local project. Follow the [guided review](docs/Pip.md) to compare, vote and learn how to handle hidden features. The CLI equivalent is `python studio.py demo pip-study`. Use the Python executable from the setup step.

### Make a character

- **Choose a reference.** One clear portrait can get you started. A relaxed face and a grin give you two useful expressions. Name the character with a short prefix. [Tag views and record identity notes](docs/Identity.md) to keep likeness consistent across poses.
- **Start with one reaction.** Save a reaction plan with its meaning, visual cue and level of exaggeration. Import a transparent square PNG. Choose the first portrait carefully. It will be your anchor.
- **Review the result.** Mark visible features and check the main cue on both backgrounds. Save the review, then select **Set anchor**. Keep a second expression reference if your character changes too much when the smile disappears.
- **Add or refine.** Import alternatives under the same reaction. Compare them alongside the selected version. Only approve a replacement once you like it. Editing an approved review reopens it. Changing the primary anchor reopens the set.
- **Export winners.** Share contains Slack PNGs and a gallery. Complete also includes native artwork, available 512 px previews, instructions and a checksum manifest. Every export has its own folder.

Try the [guided example with Pip](docs/Getting-started.md) for a complete single-reaction release, or see [face measurements](docs/Review.md) and [hands and props](docs/Anatomy.md) for detailed review.

### Working with an agent

[Download the skill ZIP](https://github.com/stevehumer/emoji-studio/releases/download/v1.2.0/Emoji-Studio-Skill.zip) for Codex and Claude Code. It includes the app and Pip examples. [Follow the install guide](docs/Skill.md) or open this checkout directly in your coding agent. Try the prompt below. The [playbook](docs/Playbook.md) works on its own if you prefer to lead the review yourself.

> Read AGENTS.md. Help me make a work emoji pack for a friend. Start with two different Happy portraits and recommend one. Once I choose, test a calm expression and one tricky prop. Check both at Slack size before we decide on the full list. Keep every approved version until I choose a replacement.

## Privacy

Quick Pack runs in the browser. The full app listens on the loopback interface. Its default workspace is `~/.emoji-studio/projects`, outside the checkout. Set `EMOJI_STUDIO_HOME` to use another private directory. Back up that directory to preserve working projects. Use one editor at a time.

Your local projects and handoffs can contain portraits, paths and personal notes. Keep them out of Git and public issues. Share only images you have permission to use. Review files before sending, especially original artwork and its metadata. If you use an external agent or image service, check what you send to that service. Neither app uploads anything to Slack.

## Development

Run `python -m unittest discover -s tests -v` in the virtual environment. The tests use the included fictional examples and temporary projects. Run the [nine agent review cases](evals/README.md) separately to test judgment. See [CONTRIBUTING.md](CONTRIBUTING.md) for the browser test checklist.

The Pip illustrations are AI-generated examples. This project is independent of Slack.

[Changelog](CHANGELOG.md) · [MIT license](LICENSE)

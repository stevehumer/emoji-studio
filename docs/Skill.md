# Install Emoji Studio for your coding agent

The [skill ZIP](https://github.com/stevehumer/emoji-studio/releases/download/v1.2.0/Emoji-Studio-Skill.zip) contains the agent instructions, local app, guides and fictional Pip artwork. Choose one installation method. Keep exactly one level of `emoji-studio/` inside your skills folder.

| Agent | Extract the ZIP into | Start in a new conversation |
| --- | --- | --- |
| Codex | `~/.codex/skills/` or `$CODEX_HOME/skills/` | `$emoji-studio` |
| Claude Code | `~/.claude/skills/` | `/emoji-studio` |

From a source checkout, you can instead run **one** of these commands with Python 3.

```sh
python tools/skill.py install codex
python tools/skill.py install claude
```

The installer copies a fixed list of public files, refuses to overwrite an existing folder and needs no network. To verify, find `SKILL.md` and `studio/studio.py` under your installed `emoji-studio` folder. A skills-only checkout of `skills/emoji-studio` also works when you open the full repository separately.

## Try it

Quick Pack runs directly in the browser. For Full Studio follow [Python setup](../README.md#start-the-app) in the checkout or installed `studio` folder. The agent can use an available image tool or review art you supply. Installing the skill does not install a model.

> Use Emoji Studio to rehearse a review with Pip in a new temporary project. Show me two coffee options at reaction size and recommend one. Wait for my vote.

> Resume my existing emoji pack. Use the approved anchor and the closest turn. Compare one new take against my current winner and preserve the original.

The default project home is `~/.emoji-studio/projects`. For existing work point `EMOJI_STUDIO_HOME` at the parent folder of your projects. Use one running editor. If the list is empty, verify the location before starting a replacement project.

For a custom setup, optionally record machine-specific launch directions in `references/local.md` under the installed skill. Keep that file private. To update, move the old skill folder outside the skills directory, install the new version and restore any local notes. To uninstall, move the installed folder out of the skills directory. Keep project backups separately.

[Identity and views](Identity.md) · [Test the agent](../evals/README.md)

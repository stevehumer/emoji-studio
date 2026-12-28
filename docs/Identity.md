# Keep a character recognizable across poses

Open **Identity notes and reference views**. Start with one clear portrait. A second expression or angle is useful when it supplies missing evidence. Two nearly identical smiles still tell you little about a neutral mouth. Leave any unseen feature open.

## Evidence by feature

Keep one editable note per feature. Name the source in the note, such as “view 1” or “approved Happy”. Choose a status based on what you know.

| Status | How to use it |
| --- | --- |
| Confirmed | Visible in a clear reference or specified by the owner. Preserve it through pose changes. |
| Inferred | A useful working guess. Verify it against another view when possible. |
| Uncertain | Conflicting or hidden. Record what you cannot see. |
| Ask | A choice the owner can resolve. Ask when it affects the current drawing. |

Click a note to edit it. Saving the same feature updates its current status. Earlier entries stay in the private project history. These are judgments about evidence, never automatic likeness scores. Keep personal details out of the artwork prompt unless needed. Review prompts before sharing them.

## Plan a turn

Select the source type and view, then **Update view**. Directions follow the nose on screen. A left profile points toward the viewer’s left. Use **Several views** for a sheet and describe panel locations. Tag additional pictures as you add them. The primary is view 0. Existing untagged views start unspecified. Check the default source type, particularly for illustrated projects.

In **Reaction plan**, select the target view and save. Exact matches appear alongside the proof. Studio lists other views in the private handoff. Check sheets manually. A render may guide the pose, but the approved illustration controls identity and style. An opposite turn cannot confirm the hidden side. A missing angle prompts inspection and never requires a scan.

## CLI example

From the checkout with its Python environment active, use the prefix of your own local project. Substitute an existing image path for the sample filename.

```sh
python studio.py view sam 0 --kind photo --angle front
python studio.py photo sam turn.png "Neutral face, solo" --kind photo --angle turn-left
python studio.py trait sam hairline confirmed "Low at the temples in views 0 and 1"
python studio.py trait sam ear uncertain "Far ear hidden by hair"
python studio.py plan sam curious --meaning "Tell me more" --cue "Tilted brow" --angle turn-left
python studio.py resume sam curious
```

Use `--angle unknown` to clear a plan's target. Omission keeps its current target. Use `view` to correct earlier tags. Use `trait` again with the same feature to resolve a question. The subject and description are private notes. Never put secrets in shell history.

## Review and privacy

Changed evidence reopens draft reviews and flags previously approved art for inspection. Adding a view cannot replace a winner. Changing the actual plan, including its target angle, requires a fresh review before release. Avoid re-marking an approved anchor unless you're ready to reopen its dependent reviews. Uncertain traits are reminders to assess relevance. Record material exceptions in the individual review.

Private notes and reference images stay outside recipient ZIPs. A handoff or an art prompt can include filenames and private notes. Check them before sending to an external service. Studio does not infer face geometry from photos or reconstruct 3D models.

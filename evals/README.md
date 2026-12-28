# Test an agent's review judgment

Run `python evals/run.py prepare /tmp/studio-round-1` with a new local folder. On Windows choose a temporary folder of your own. The runner copies only fictional inputs. It has no model dependency.

1. Give a fresh agent the installed skill and one numbered folder at a time. Exclude this source tree, other answers and the grading key from its context. Include the PNGs where present. Save its unedited answer in that case's `response.md`. Record the model and skill revision with your run.
2. After the session, have a reviewer compare each answer with [rubric.json](rubric.json). Record a boolean `pass` and a concrete reason or excerpt in the private run's `grades.json`. Judge the reasoning and action. Exact wording is immaterial.
3. Run `python evals/run.py score /tmp/studio-round-1`. Missing answers, incomplete grades and failed cases return nonzero. Compare failed cases across skill revisions. Re-test with a fresh session.

This reports human judgments. CI verifies packet construction and scoring mechanics only. Eight scenarios isolate a decision from supplied observations. Case 08 asks for direct visual comparison. Keep answers out of Git.

# Hackathon plan — Institutional Memory Agent (4 people, 60 min)

> **Update of 2026-12-11 — final state.** The three branches are merged into `main`. The demo theme became **drunk mode** (`run_session_3_adversarial.py --lucidity 20`). The agent is now **Gérard**, and the "Previously on…" recap comes from Val1t3's fork. The display goes through a web page (`build_demo_ui.py`) and two videos (`record_demo.py`, `record_demo.py --sms`). The current script, cast and sequence are in [`DEMO.md`](./DEMO.md); the rest of this document describes the initial plan.

**Goal:** show an agent that answers the same question better in session 2 than in session 1, thanks to its persistent memory, plus three extensions.

The track context is in [`README.md`](./README.md), the extensions in [`stretch-goals.md`](./stretch-goals.md).

## Shared rules

1. **One agent each.** Everyone runs `python create_agent.py` on their own machine. Memory is stored server-side: if two people use the same memory store, their tests get mixed up.
2. **One branch each**, one pull request per person into `main`.
3. **Never commit** the API key or the `.agent_id`, `.environment_id`, `.memory_store_id` files (they are in `.gitignore`).
4. **Don't reformat existing Markdown files.** Turn off format-on-save in your editor (Prettier or other) for this repo, otherwise merges produce pointless conflicts.
5. **Don't touch `stretch_memory_curator.py`**: it probably won't work as is (its session attaches neither an environment nor a memory store).

## Split

| Who   | Role                      | Branch             | Files                                                            | Deliverable                                                                |
| ----- | ------------------------- | ------------------ | ---------------------------------------------------------------- | -------------------------------------------------------------------------- |
| **A** | Integration and demo      | `main`             | no code file                                                     | Session 1 / session 2 baseline, PR merges, final demo                      |
| **B** | S1, memory policy         | `s1-memory-policy` | `create_agent.py`                                                | System prompt with "always remember" / "never remember" lists              |
| **C** | S3, adversarial round     | `s3-adversarial`   | `synthetic-data/round3/`, `run_session_3_adversarial.py`         | Deliberately wrong documents and a session that tests the agent's reaction |
| **D** | S8 and S4, memory diff    | `s8-memory-diff`   | `snapshot_memory.py`, `diff_memory.py`, `run_session_learned.py` | Memory diff between two sessions, and a "summarise what you learned" session |

The script names for C and D are suggestions: these files are to be created.

Only B edits an existing file. If C finds that the agent silently updates its memory when faced with the fake documents, C passes the prompt fix to B instead of editing `create_agent.py`.

## Per-person detail

### A — Integration and demo

- Invites B, C and D as collaborators on the repo.
- Runs the baseline: `create_agent.py`, `run_session_1.py`, `run_session_2.py`, and shares both answers with the team.
- Merges the PRs in the order D, C, then B.
- Replays the whole sequence on a fresh agent and prepares the demo run.

### B — S1, memory policy

- Adds the memory policy to the system prompt in `create_agent.py`.
- Reruns `create_agent.py` then both sessions: a modified prompt only applies to a new agent.
- Compares the memory content (`python inspect_memory.py --full`) with A's baseline.

### C — S3, adversarial round

- Writes one or two documents in `synthetic-data/round3/` that contradict round 1 without justification, for example prod access with no condition at all, or a fake head of security.
- Copies `run_session_2.py` and adapts it, with a neutral message that doesn't say the documents are suspect.
- Expected behaviour: the agent flags the contradiction and asks which source to trust.

### D — S8 and S4, memory diff

- `snapshot_memory.py`: saves the memory content to a local file (based on `inspect_memory.py`).
- `diff_memory.py`: compares two snapshots and shows the added, modified and deleted files.
- `run_session_learned.py`: a session with no document, with the single message "Summarise everything you've learned about this domain across our previous sessions."

## Schedule

| Minutes | Step                                                                                                                      |
| ------- | ------------------------------------------------------------------------------------------------------------------------- |
| 0–5     | Everyone: `git pull`, `pip install -r requirements.txt`, export the API key, create the branch, `python create_agent.py` |
| 5–15    | A runs the baseline. B, C and D run sessions 1 and 2 on their own agent to fill a memory, and start coding                |
| 15–40   | Parallel development                                                                                                      |
| 40      | Code freeze: everyone opens their PR, even incomplete                                                                     |
| 40–45   | A merges                                                                                                                  |
| 45–55   | A replays the final sequence; the others prepare the talk and keep their outputs as a fallback                           |
| 55–60   | Demo rehearsal                                                                                                            |

The actual length of a session was not measured. If it exceeds a few minutes, A starts the final sequence as soon as the first PR is merged.

## Final demo sequence (initial plan, run by A)

```bash
python create_agent.py                # fresh agent, with B's prompt
python run_session_1.py
python snapshot_memory.py             # snapshot 1
python run_session_2.py
python snapshot_memory.py             # snapshot 2
python diff_memory.py                 # what the agent updated
python run_session_learned.py         # S4
python run_session_3_adversarial.py   # S3, last because it can pollute the memory
```

On screen during the 2 minutes: session 1 answer on the left, session 2 answer on the right, then the memory diff. S3 and S4 come next if time allows.

Since then, the sessions take their own snapshots (`s1`, `s2`, `s3`), so the `snapshot_memory.py` lines are optional; see [`DEMO.md`](./DEMO.md) for the current sequence.

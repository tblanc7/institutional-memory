# CLAUDE.md

Hackathon starter "Institutional Memory Agent" (Claude Managed Agents + memory store). The agent is **Gérard** (from Val1t3's "Plus belle la prod" fork): 25 years at the company, he grumbles when processes change, then gives in and gives the right answer. The demo theme is **drunk mode**: a session can be declared only N% lucid, and what it learns can never overwrite a more reliable memory. The demo script, the fictional cast and the full sequence are in [DEMO.md](DEMO.md); the team's original plan is in [PLAN.md](PLAN.md).

## Commands

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="sk-ant-..."

python create_agent.py                            # Gérard + environment + memory store (IDs in .agent_id, .environment_id, .memory_store_id)
python run_session_1.py                           # round1 docs, outputs/session1.txt, snapshot s1
python run_session_2.py                           # round2 docs (contradictions), outputs/session2.txt, snapshot s2
python previously_on.py                           # s1 -> s2 diff narrated as a soap-opera recap (film-set page)
python run_session_3_adversarial.py --lucidity 20 # fake round3 docs in drunk mode, snapshot s3
python run_session_learned.py                     # "what have you learned?", memory read-only
python build_demo_ui.py --serve                   # demo page from outputs/, no API call
python record_demo.py                             # demo page walkthrough -> outputs/demo.mp4
python record_demo.py --sms                       # demo_sms.html cartoon -> outputs/demo_sms.mp4
python inspect_memory.py --full                   # raw memory content
python diff_memory.py [s1 s2]                     # command-line diff of two snapshots
```

Offline check: `python -m py_compile *.py`, `python previously_on.py --dry-run` and `python diff_memory.py` on snapshots in `outputs/memory_snapshots/`, `python build_demo_ui.py`.

## Architecture

- `create_agent.py`: Gérard's system prompt (`SYSTEM_PROMPT`: voice, B's ALWAYS/NEVER memory policy, memory file format, how to face a contradiction) and provisioning. `--sloppy-notes` appends a deliberately sloppy note-taking style; it is not drunk mode. **Every run creates a new agent and an empty memory store** and overwrites the ID files.
- `run_session_*.py`: same `TEST_QUESTION` in every file (keep them identical), documents inlined in the message, event streaming, then `inspect_memory.save_snapshot("sK")` at the end (sessions 1, 2, 3).
- `run_session_3_adversarial.py --lucidity N`: drunk mode. The rules are appended to the user message; the agent stamps what it learns `[lucidity: N% | ...]` and writes `LUCIDITY.md` in its memory.
- `inspect_memory.py`: inspection CLI and the shared helpers `fetch_memories(client, store_id)` and `save_snapshot(label)` (`outputs/memory_snapshots/<label>.json`). `snapshot_memory.py` and `diff_memory.py` use the same folder and format.
- `previously_on.py`: `diff_snapshots()` (added, removed, modified, renamed), `narrate()` (Messages API), `render_page()` bakes the recap into `web/previously_on.html` between the `/*RECAP*/ ... /*END_RECAP*/` markers and writes `outputs/previously_on.html`.
- `build_demo_ui.py`: static page from `outputs/` (Answers, Memory, Drunk mode, Morning after tabs; `?play` autoplay). Memory diffs come from `memory_after_sessionK.txt` if present, otherwise from the `sK` snapshots of the current store.
- `demo_sms.html`: self-contained one-minute cartoon mock-up (no API call). The 12-hour sandbox it shows is a concept, not implemented.
- `stretch_memory_curator.py`: stretch goal S2, unmodified and not working as is. `memory_backend.py`: deprecated, do not use.
- `synthetic-data/round1`, `round2` (dated policy update of 2026-05-15 and May 2026 re-org), `round3` (deliberately wrong, undated, unsigned).

## Design rules (keep them)

- **The personality lives in the answers, never in the memory.** Files under `/mnt/memory/` stay factual, dated, neutral, in English, with the `Source:`, `Effective since:`, `Supersedes:` lines.
- Facing a dated, signed update, Gérard grumbles briefly then gives the new rule. Facing an undated, unsigned claim, he does not give in: he flags the contradiction and asks which source to trust. He never presents an old process as valid.
- A low-lucidity claim never overwrites a higher-lucidity memory.
- The recap narration only uses facts from the diff: no invention.
- Everything in the repository is in English: user-facing text, prompts, memory, code, comments and docs. The proper nouns "Plus belle la prod" and "Gérard" stay as they are. All characters are fictional.

## API and models

- Memory stores: `client.beta.memory_stores.*`. The SDK (`anthropic>=0.116.0`) sends the `agent-memory-2026-07-22` header itself: do not add `managed-agents-2026-04-01` on these calls (400). `order_by` is no longer honored by list: sort client-side. Iterate over the result of `list()` (auto-pagination) rather than over `page.data`.
- The agent runs on `claude-sonnet-4-6` (the starter's original choice). The narration calls `claude-opus-5-5` via `client.beta.messages.create` with `fallbacks="default"` (beta `server-side-fallback-2026-07-01`); check `stop_reason == "refusal"`.

## Precautions

- `create_agent.py`, `run_session_*.py`, `snapshot_memory.py`, `inspect_memory.py` and `previously_on.py` (except `--dry-run` and `--replay`) call the API; the agent and session scripts are paid: ask before running them.
- Do not commit `.agent_id`, `.environment_id`, `.memory_store_id`, `.curator_agent_id` or `outputs/`.

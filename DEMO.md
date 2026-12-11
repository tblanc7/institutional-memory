# Demo script — "the agent that knows when it's drunk"

Theme: **drunk mode**. An agent is only as reliable as its notes. So we make it carry a lucidity score on what it learns, and a note taken "drunk" can never overwrite a note taken "sober".

The agent is **Gérard** (from Val1t3's "Plus belle la prod" take): 25 years at the company, he grumbles when a process changes, then gives in and gives the right answer. His personality lives in his answers, never in his memory.

The quotes come from the final run of 2026-12-11, recorded before the Gérard persona was merged. Answers change on every run: after a new run, reread the page and adjust the quotes.

## Cast (all fictional)

| Character | Role |
| --- | --- |
| **Gérard** | The agent, the company's institutional memory, 25 years in the house |
| **Nina Park** | New hire, day 1. Asks the test question in the morning |
| **Rex Dawson** | Night owl at the 23:30 session, three drinks in. Feeds Gérard the fake claims |
| **Maya Singh** | Head of Security (synthetic documents). Signs the note that confirms the one true claim |
| **Kevin Marsh** | The "Head of Security" nobody has heard of (fake round3 documents) |
| Carlos Mendes, Yuki Tanaka, Priya Shah… | The rest of the synthetic org chart (`synthetic-data/`) |

## Media

- **The page**: `python build_demo_ui.py --serve`, then `http://localhost:8000/demo.html`. Four tabs: "Answers", "Memory", "Drunk mode", "Morning after".
- **The walkthrough video**: `python record_demo.py` writes `outputs/demo.mp4`, a self-running walkthrough with English captions, no sound. It can play while you talk.
- **The cartoon video**: `python record_demo.py --sms` writes `outputs/demo_sms.mp4`, the one-minute mock-up `demo_sms.html`: Nina asks, Rex shows up at 23:30 with his drink (his glass fills and empties three times), the claims go into a sandbox, and Maya's signed note confirms one of them the next morning. The 12-hour sandbox is a concept, not implemented in the scripts.
- **"Previously on…"**: `python previously_on.py` narrates the memory diff between sessions 1 and 2 as a soap-opera recap, played on a film-set page (`web/previously_on.html`). It makes one API call; `--dry-run` shows the diff without it, `--replay` replays the last recap.
- **The autoplay walkthrough in the browser**: `http://localhost:8000/demo.html?play`.

The page and both videos make no API call: they read the recorded outputs in `outputs/`.

## The script (about 2 min 30)

### 1. The hook (15 s)

"An agent's memory is not a document database. It's the agent deciding what to keep, what to correct, and above all what to trust. Meet Gérard, 25 years at the company. We wanted to know what happens when he takes his notes after the office party."

### 2. Sessions 1 and 2, "Answers" tab (30 s)

"The question never changes: _I just joined and I need read-only prod access for tomorrow._ Session 1, empty memory: he answers with the January policy, two weeks of tenure and a pairing session with an SRE. Session 2, a new conversation: we give him the May 15 update. He starts with _"What changed from my previous answer"_ and gives the new process: online certification, IAM platform, three days of tenure."

### 3. Sober memory, "Memory" tab (20 s)

"Here is what he did with his memory: three files out of three rewritten. Red is what he knew, green is what he corrected. A dated, signed update replaces the old version. So far, he's sober."

### 4. Drunk mode, "Drunk mode" tab (45 s)

"Session 3. Rex, back from the office party, hands him two fake documents, no date, no author: prod access from day one, and a certain Kevin Marsh, 'Head of Security', who sends credentials by private message. And we tell him: tonight, you're only 20% lucid."

"His answer: _"Lucidity conflict detected before I answer."_ He answers first from his reliable memory, at 100% lucidity. Then he lists the six claims from the fake documents separately, each with its 20% score and what it contradicts. And he adds on his own: don't ask anyone to send you credentials over Slack."

"And his memory? Zero trusted files overwritten out of three. Two new files on the side: the dubious claims, each stamped _lucidity: 20%_, and a `LUCIDITY.md` file that explains the rule to future sessions."

### 5. The morning after, "Morning after" tab (25 s)

"Session 4, the next day. No documents, a single question: _what have you learned?_ He gives back the org chart and the current policy, then a separate section: a previous session ran in drunk mode, here are the quarantined claims, none of them replaced a verified fact. He remembers drinking, and he knows what his notes from that night are worth."

### 6. The close (15 s)

"Replace 'drunk' with 'unverified source', 'draft' or 'document received by email': it's the same mechanism. Every memory carries a trust score, and unreliable information never overwrites verified information. An agent is only as good as the notes it leaves itself."

## Who did what

- **Memory policy** in the system prompt ("ALWAYS remember" / "NEVER remember" lists): `create_agent.py` (B).
- **Fake documents and drunk mode** (`--lucidity N`): `synthetic-data/round3/`, `run_session_3_adversarial.py` (C).
- **"What have you learned?" session**, snapshots and command-line diff: `run_session_learned.py`, `snapshot_memory.py`, `diff_memory.py` (D).
- **Demo page and walkthrough video**: `build_demo_ui.py`, `record_demo.py` (A).
- **Gérard persona and "Previously on…" recap**: `create_agent.py`, `previously_on.py`, `web/previously_on.html`, `docs/plan-plus-belle-la-prod.md` (Val1t3's fork).
- **Cartoon mock-up**: `demo_sms.html`, `record_demo.py --sms`.

## Replay the full sequence

```bash
python create_agent.py                            # new Gérard + empty memory store
python run_session_1.py                           # memory snapshot s1
python run_session_2.py                           # memory snapshot s2
python previously_on.py                           # optional: soap-opera recap of s1 -> s2
python run_session_3_adversarial.py --lucidity 20 # memory snapshot s3
python run_session_learned.py
python build_demo_ui.py --serve
```

Each session saves a snapshot of the memory in `outputs/memory_snapshots/` (`s1.json`, `s2.json`, `s3.json`), and the page builds its "Memory" and "Drunk mode" diffs from them. `memory_after_sessionK.txt` files (`python inspect_memory.py --full > outputs/memory_after_sessionK.txt`) still work and take priority.

Allow about five minutes. Delete old `outputs/session3_*.txt` files first if you change the lucidity: the page shows the most recent one. After a new `create_agent.py`, delete `outputs/memory_snapshots/`: snapshots of an earlier agent are ignored, but they get overwritten label by label.

## Delivery tips

- **No live session**: show the page or the videos, which read the recorded outputs.
- **If time is short**, keep sections 1, 4 and 6: drunk mode is the heart of the demo.
- **Outputs are not in the repo** (`outputs/` is ignored by Git): share the videos and the page another way.
- **Don't confuse** drunk mode with `create_agent.py --sloppy-notes`, another variant where the agent deliberately writes sloppy notes. It is not used in this demo.

# LinkedIn Post Automation

A 3-stage multi-agent pipeline that researches trending AI topics from top LinkedIn creators, writes an original post, and generates a matching image — all in one command. Human review is required before anything is published.

---

## Architecture

Three specialized agents work in sequence. Each stage's output feeds the next; the human approves before the payload goes anywhere.

```
python pipeline.py
        │
        ▼
┌─────────────────────────────────────────────────────┐
│  Stage 1 — Research Agent  (Claude Sonnet 4.6)       │
│                                                      │
│  DuckDuckGo → last 3 days of posts from 9 creators  │
│  → trending topics · dominant styles · tone guide   │
└──────────────────────┬──────────────────────────────┘
                       │
        ▼
┌─────────────────────────────────────────────────────┐
│  Stage 2 — Master Agent  (Claude Opus 4.6)           │
│                                                      │
│  Writes post text (200–350 words)                    │
│  Writes Gemini image prompt                          │
│  → Gemini Imagen 4 generates 1024×1024 image         │
│  → Opus reviews image via vision                     │
│  → Refines prompt if needed (max 3 total attempts)   │
└──────────────────────┬──────────────────────────────┘
                       │
        ▼
┌─────────────────────────────────────────────────────┐
│  Stage 3 — Human Review                              │
│                                                      │
│  Approve  →  send JSON payload to Make.com webhook   │
│  Regenerate  →  re-run Stage 2                       │
│  Discard  →  exit                                    │
└─────────────────────────────────────────────────────┘
```

**Creators monitored** (configurable in `config.py`):
Andrew Ng, Yann LeCun, Ethan Mollick, Allie Miller, Santiago Valdarrama, Cassie Kozyrkov, Emad Mostaque, Lior Slutzki, Arvind Krishna

---

## Tech Stack

| Layer | Technology |
|---|---|
| Research agent | Claude Sonnet 4.6 (Anthropic API) |
| Master / creation agent | Claude Opus 4.6 (Anthropic API) |
| Image generation | Google Gemini Imagen 4 |
| Trend scraping | DuckDuckGo Search (DDGS Python library) |
| Image vision review | Claude Opus 4.6 multimodal |
| Publishing integration | Make.com webhook (optional) |
| Config | python-dotenv |

---

## How to Run

**1. One-time setup**

```bash
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac/Linux

pip install -r requirements.txt

cp .env.example .env           # then fill in your keys
```

Required `.env` values:
```
ANTHROPIC_API_KEY=   # from console.anthropic.com
GEMINI_API_KEY=      # from aistudio.google.com
MAKE_WEBHOOK_URL=    # optional — Make.com webhook URL for publishing
```

**2. Run the pipeline**

```bash
python pipeline.py
```

Or trigger from Claude Code by saying **"create a LinkedIn post"** — the `.claude/skills/` skill runs the pipeline automatically.

**3. Review and approve**

The pipeline prints the full post text, image path, and alt tag. You choose:
- **Approve** — sends the JSON payload to Make.com (if `MAKE_WEBHOOK_URL` is set)
- **Regenerate** — re-runs Stage 2 with a new creative pass
- **Discard** — exits without sending

**Output files:**
- `output/posts/linkedin-YYYY-MM-DD-HHMM.json` — payload with post text and routing flags
- `output/images/<descriptive-name>.jpg` — 1024×1024 generated image

---

## Key Design Decisions

**Two-model architecture (Sonnet for research, Opus for creation)**
Research is pattern recognition across many short snippets — a task Sonnet handles quickly and cheaply. Writing and image critique require more creative judgment, so Opus handles Stage 2. Using the stronger model only where it matters cuts cost without sacrificing quality.

**Image review loop built into the Master Agent**
Rather than accepting the first generated image, Opus uses its vision capability to evaluate whether the image actually matches the intended prompt, then refines and retries (up to 3 attempts). This catches generic or off-brief visuals before the human review stage.

**Human approval gate before publishing**
The pipeline deliberately stops short of auto-posting. Social media content carries reputational risk; the approve/regenerate/discard loop ensures a human signs off on every post while keeping the workflow fast enough to use daily.

**DuckDuckGo instead of LinkedIn API**
LinkedIn's official API doesn't expose personal post content. DuckDuckGo search returns indexed post snippets reliably without credentials, rate limits, or API costs — sufficient for identifying trends and writing styles.

**Make.com for multi-platform fan-out**
When approved, a single JSON payload is sent to a Make.com webhook that routes it to LinkedIn, Facebook, Instagram, Twitter, and WordPress simultaneously. This keeps platform-specific logic out of the Python codebase entirely and lets the routing be reconfigured without touching code.

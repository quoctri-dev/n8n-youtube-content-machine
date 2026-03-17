# YouTube → Multi-Platform Content Machine

![n8n](https://img.shields.io/badge/n8n-workflow-orange) ![Python](https://img.shields.io/badge/Python-3.11-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green) ![Docker](https://img.shields.io/badge/Docker-compose-blue) ![Gemini](https://img.shields.io/badge/AI-Gemini-purple)

1 YouTube URL in → X thread + LinkedIn post + blog intro out. Powered by n8n + custom Python transcript service + AI.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                  Google Sheets (Input)                          │
│  youtube_url | video_title | status | x_thread | linkedin_post │
│              | blog_intro  | processed_date                     │
└───────────────────────┬─────────────────────────────────────────┘
                        │ row added trigger
                        ▼
               ┌─────────────────┐
               │   n8n (Docker)  │
               │                 │
               │  Extract Video  │
               │       ID        │
               │       ↓         │
               │  Transcript  ───┼──► transcript-service:8000
               │   Service       │    (Python + FastAPI + Docker)
               │       ↓         │
               │  AI Router  ────┼──► Gemini API (swappable)
               │       ↓         │
               │  Parse Output   │
               │  (X + LinkedIn  │
               │   + Blog Intro) │
               │       ↓         │
               │ Sheets Update   │
               └─────────────────┘
```

**Workflow: 7 Nodes**
```
[Sheets Trigger] → [Extract Video ID] → [Transcript Service]
→ [AI Router] → [Parse AI Response] → [WP/Sheets Update] → [Sheets Update]
```

## Prerequisites

- Docker + Docker Compose
- Google AI Studio API key (free): https://aistudio.google.com
- Google account (for Sheets trigger)

## Quick Start

```bash
# 1. Clone repo
git clone https://github.com/quoctri-dev/n8n-youtube-content-machine.git
cd n8n-youtube-content-machine

# 2. Configure secrets
cp .env.example .env
# Edit .env — add GEMINI_API_KEY and N8N_ENCRYPTION_KEY

# 3. Start services
docker-compose up -d --build

# 4. Test transcript service
curl http://localhost:8000/health
# Expected: {"status":"ok"}

curl "http://localhost:8000/transcript/dQw4w9WgXcQ/summary-ready?max_words=500"
# Expected: JSON with transcript data

# Access n8n: http://localhost:5678
```

## Google Sheets Template

Create a sheet with these 7 columns:

| youtube_url | video_title | status | x_thread | linkedin_post | blog_intro | processed_date |
|-------------|-------------|--------|----------|---------------|------------|----------------|
| https://youtube.com/watch?v=... | | pending | | | | |

- **youtube_url** — trigger column (add a URL to start the workflow)
- **video_title** — filled automatically by workflow
- **status** — `pending` → `processing` → `done`
- **x_thread** — generated X/Twitter thread (5-7 tweets)
- **linkedin_post** — generated LinkedIn post
- **blog_intro** — generated blog introduction (300 words)
- **processed_date** — timestamp when completed

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Service health check |
| GET | `/transcript/{video_id}` | Full transcript |
| GET | `/transcript/{video_id}/summary-ready` | Trimmed transcript (default 3000 words) |

**Parameters:**
- `lang` — language code (default: `en`)
- `max_words` — max words for summary-ready (default: `3000`)

## AI Provider Swap

Only 2 things to change when switching provider:

1. **AI Router node** — update the HTTP URL + auth header
2. **Parse AI Response node** — uncomment matching `extractText` line

| Provider | URL | Response path |
|----------|-----|---------------|
| Gemini (default) | `generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent` | `candidates[0].content.parts[0].text` |
| OpenAI | `api.openai.com/v1/chat/completions` | `choices[0].message.content` |
| Claude | `api.anthropic.com/v1/messages` | `content[0].text` |

## Troubleshooting

**1. transcript-service not starting**
```bash
docker-compose logs transcript-service
# Check pip install errors in build output
```

**2. Transcript endpoint returns 400**
- Video may have no captions (auto-generated or manual)
- Try a different `lang` parameter: `?lang=vi` or `?lang=en`
- Some videos disable transcript access

**3. n8n "connection refused" to transcript-service**
- From inside n8n Docker, use `http://transcript-service:8000` (not localhost)
- Services communicate via Docker internal network

**4. AI response parse error**
- Check AI Router node response in n8n execution log
- Verify GEMINI_API_KEY is set correctly in `.env`
- Ensure prompt output format matches TITLE/META/CONTENT pattern

**5. Google Sheets not updating**
- Verify OAuth2 credentials are connected in n8n
- Check that column names in Sheet match exactly (case-sensitive)

## Security

- API keys stored in `.env` (never committed)
- `.env.example` is the safe template for collaborators
- n8n credentials encrypted with `N8N_ENCRYPTION_KEY`

## License

MIT

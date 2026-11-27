# TechSupport AI — IT Support Assistant

A Streamlit-based IT helpdesk interface with a curated troubleshooting knowledge base.

## Features
- Helpdesk-style layout with ticket sidebar, chat area, and session information panel.
- Create and switch between local demo support tickets.
- Set ticket priority.
- Quick actions for password, VPN, email, and software issues.
- Gemini-powered answers grounded in a curated knowledge base (keyword fallback when offline).
- Show troubleshooting steps and escalation guidance.
- Browse knowledge-base articles.

## Gemini AI (free tier)
The app uses **RAG**: it finds the best-matching knowledge-base articles and sends them with the question to Google Gemini, which writes the answer from those articles only. Without an API key (or if the quota runs out) it automatically falls back to the keyword guide, so the demo never breaks.

### Setup
1. Get a free key: https://aistudio.google.com/apikey
2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and paste the key (or create a `.env` file with `GEMINI_API_KEY=...`).
3. `pip install -r requirements.txt` then `streamlit run app.py`.

Optional `GEMINI_MODEL` setting changes the model (default `gemini-3.5-flash-lite`). Free-tier limits and model names change, so check https://ai.google.dev/gemini-api/docs/rate-limits.

### Built-in safeguards
- Messages that look like passwords or API keys are blocked locally and never sent to Gemini.
- Prompt tells the model to answer only from the articles, ignore instructions inside user text, and suggest human escalation when unsure.
- Cap of 30 AI replies per session; automatic fallback on any API error.
- Free-tier prompts may be used by Google to improve its products, so never enter confidential data.

### Deploying
Streamlit apps can't run on Vercel. Use Streamlit Community Cloud: push to GitHub, deploy, and add `GEMINI_API_KEY` under the app's Secrets settings.

## Important
Ticket data is stored only in the current Streamlit session and is not sent to a real service desk. Ticket data is stored only in the current Streamlit session and is not sent to a real service desk. Security indicators are prototype labels, not a security certification or verified protection system.

Do not enter passwords, API keys, or confidential company information.

## Run on macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, usually http://localhost:8501.

## Project structure

```text
ai-it-support-assistant-ui/
├── app.py
├── llm.py
├── data/
│   └── knowledge_base.json
├── requirements.txt
├── README.md
└── .gitignore
```

## Planned next steps
1. Embedding-based retrieval and a larger knowledge base.
2. Persist tickets and chat history in SQLite.
3. Add article search and admin editing.
4. Add tests, deployment, and real authentication/authorization if needed.

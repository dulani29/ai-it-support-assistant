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

## Technology Stack

- Python
- Streamlit
- Google Gemini API
- JSON
- Retrieval-Augmented Generation (RAG)
- Git & GitHub

## Project Structure

```text
ai-it-support-assistant-ui/
├── app.py
├── llm.py
├── data/
│   └── knowledge_base.json
├── .streamlit/
│   └── secrets.toml.example
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation & Setup

**1. Clone the repository**

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ai-it-support-assistant-ui
```

**2. Create and activate a virtual environment**

```bash
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure Gemini API**

Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey).

Create `.streamlit/secrets.toml` and add:

```toml
GEMINI_API_KEY = "YOUR_API_KEY"
```
Optional `GEMINI_MODEL` setting changes the model (default `gemini-3.5-flash-lite`). Free-tier limits and model names change, so check https://ai.google.dev/gemini-api/docs/rate-limits.

**5. Run the application**

```bash
streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Security Notice

- Never upload API keys or confidential information to GitHub.
- Do not enter passwords or sensitive company information.
- Ticket data is stored only in the current Streamlit session.
- Security safeguards are prototype-level and are not a security certification.

## Future Improvements

- Embedding-based semantic search.
- SQLite database integration.
- Persistent ticket and chat history.
- Knowledge-base article search and management.
- User authentication and role-based access control.
- Automated testing and deployment.


### Built-in safeguards
- Messages that look like passwords or API keys are blocked locally and never sent to Gemini.
- Prompt tells the model to answer only from the articles, ignore instructions inside user text, and suggest human escalation when unsure.
- Cap of 30 AI replies per session; automatic fallback on any API error.
- Free-tier prompts may be used by Google to improve its products, so never enter confidential data.

## Important
Ticket data is stored only in the current Streamlit session and is not sent to a real service desk. Ticket data is stored only in the current Streamlit session and is not sent to a real service desk. Security indicators are prototype labels, not a security certification or verified protection system.


## Project Status

Educational prototype – ongoing development.

**Developed as a personal IT Support and AI learning project.**
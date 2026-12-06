# Speak-to-Apply (MVP)

A voice-first resume builder that recommends jobs and pre-fills applications. **You always click Submit yourself.**

Built as a lean-startup course prototype. Two web apps:

| App | Port | What it does |
|---|---|---|
| `speak/` **Speak-to-Apply** | 8002 | Paste LinkedIn text, upload a PDF, or dictate → voice "anything new?" → job preferences + 0–3 multiple-choice follow-ups → editable resume with added/reworded parts highlighted, + PDF → top 5 jobs with a fit score out of 10 → pre-filled application |
| `hirehub/` **HireHub** | 8001 | Fictional job portal with 30 Product Manager jobs in France. Application form, pre-fill API, confirmation email (Brevo), recruiter view at `/recruiter` |

**Fit score** = 60% requirements match (years of experience, domain and skills, education, language) + 40% preference match (pay, location, remote/office, company size). Seniority is judged on years of experience only, never on job titles.

## Stack (open-weight models, free tiers)
- FastAPI + vanilla JS, SQLite
- Groq: **Whisper-large-v3-turbo** (speech-to-text), **gpt-oss-120b** (structuring, follow-ups, tailoring)
- PyMuPDF (PDF reading and resume PDF), Brevo (email)

**Resume format:** the downloaded PDF and the resume attached to applications follow the ESSEC CV template (Education, Projects, Work Experience, Certifications, Skills; Times, dates on the right). The layout lives in `speak/resume_pdf.py`.

## Live demo in GitHub Codespaces (free, no install)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/rutvikbaxi/speak-to-apply?quickstart=1)

1. One time: add your keys as Codespaces secrets at **github.com/settings/codespaces → New secret**, and give each one access to this repo:
   `GROQ_API_KEY` (required for real AI; without it the app runs on sample output), and optionally `BREVO_API_KEY` and `BREVO_SENDER_EMAIL` for confirmation emails.
2. Click the badge above → **Create codespace**. Setup takes about 2 minutes, then both apps start on their own.
3. The terminal prints the public links (like `https://<codespace-name>-8002.app.github.dev`). Share the Speak-to-Apply link.
4. If others can't open it, go to the **PORTS** tab, right-click ports 8001 and 8002, and choose **Port Visibility → Public**.

The links work only while the codespace is running. It stops after about 30 minutes without activity; reopen it from github.com/codespaces and the apps restart automatically (the URL stays the same). Free GitHub accounts include about 60 hours of Codespaces a month.

To restart the apps by hand: `bash start.sh`

## Run on a Mac
1. Put your keys in `../hirehub-keys/keys.env` (next to this folder):
   ```
   GROQ_API_KEY=...
   BREVO_API_KEY=...
   BREVO_SENDER_EMAIL=you@example.com
   ```
2. Double-click `start.command` (or run `./start.command`). It opens http://localhost:8002.

Offline test without keys: `cd speak && MOCK_LLM=1 uvicorn app:app --port 8002` (with HireHub running on 8001).

## Other pages
- Recruiter view: http://localhost:8001/recruiter (user `recruiter`, password `hirehub-demo`)
- Build-measure-learn metrics: http://localhost:8002/stats

## Hosting
Each app has a `Dockerfile`. `deploy.py` deploys both to Hugging Face Docker Spaces, which now needs an HF PRO plan.

See `NEXT_ITERATION.md` for planned changes. All companies and jobs in HireHub are fictional.

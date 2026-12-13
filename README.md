 NoticeRadar — Your Campus. Decoded.

### AI-Powered Campus Intelligence System

NoticeRadar is an intelligent campus information management platform that transforms scattered university announcements and notices into personalised, verified and actionable information.

Students often miss important academic deadlines, internship opportunities, scholarship announcements and university updates because information is distributed across multiple notices and platforms.

**NoticeRadar solves this problem using Generative AI, automated deadline detection and intelligent notifications.**

Our goal is simple: Help students stay informed, organised and one step ahead.

---

> **Current state:** upload, rule-based deadline extraction, source evidence and the collision radar run locally. Generative AI, notifications and AWS are not connected yet. See [Status](#status).

## 💡 The Problem

University students deal with information overload:

- Important deadlines get buried in lengthy PDF notices.
- Students struggle to identify notices relevant to them.
- Eligibility criteria and required documents are often overlooked.
- Multiple deadlines can overlap.
- Updated notices may contain changes that students miss.
- There is no centralised system to manage campus announcements.

## ✨ Our Solution

NoticeRadar acts as a personal campus intelligence assistant.

Upload a university notice, and NoticeRadar analyses it, extracts important information, identifies deadlines, detects potential conflicts and converts announcements into actionable tasks.

---

## 🚀 Key Features

### 1. AI Notice Intelligence
- Upload and analyse PDF notices.
- Automatically extract important dates and deadlines.
- Identify eligibility criteria and required documents.
- Generate concise summaries.
- Categorise academic, internship, scholarship and extracurricular notices.

### 2. Deadline Collision Radar
- Detect overlapping deadlines.
- Identify multiple activities occurring within short time windows.
- Generate priority-based warnings.
- Display upcoming deadlines and countdowns.

### 3. TrustTrace — Evidence-Based AI
- Display original source text for extracted information.
- Reference relevant PDF pages.
- Allow users to verify and correct extracted information.
- Reduce the risk of AI-generated misinformation.

### 4. Personalised Notice Filtering
- Customise student profiles.
- Filter notices based on branch, year and interests.
- Identify relevant academic and extracurricular opportunities.

### 5. Ask NoticeRadar
- Ask questions about uploaded notices.
- Understand eligibility requirements.
- Retrieve required documents and instructions.
- Generate answers grounded in source documents.

### 6. Deadline Autopilot
- Automated deadline reminders.
- Scheduled email notifications.
- Upcoming and overdue task tracking.
- Customisable reminder schedules.

### 7. Notice Change Detection
- Compare different versions of notices.
- Highlight changes in deadlines and eligibility.
- Notify users about important updates.

### 8. Daily Briefing
- Personalised daily task summaries.
- Priority-based recommendations.
- Highlights of upcoming opportunities and deadlines.

### 9. Campus Pulse
- Centralised campus announcement feed.
- Important updates and upcoming events.
- Discovery of relevant student opportunities.

### 10. Additional Planned Features
- Notice Graph — connect related notices and opportunities.
- Opportunity Matching — discover relevant internships and scholarships.
- Opportunity Streak — track task completion.
- Collaborative Reminders — share selected deadlines.
- Multilingual Notice Reader.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, AWS Lambda |
| API | Amazon API Gateway |
| AI / GenAI | Amazon Bedrock |

---

## Status
**Phase 2, running locally.** Working: PDF upload, rule-based extraction, source sentence and page for every
deadline, confirm / correct / done, collision radar, 14-day overview, saved data (`backend/.data/`).

Limits:
- The extractor is rules, not AI. Tested on the fictional PDFs in `samples/`, **not on real college notices**.
  Check every date against its source. Dates it skipped are listed under each notice.
- Text PDFs only (no scans), up to 4 MB and 30 pages.
- Single user, no login. Run locally only.

Not built yet: any AWS integration, reminders, Ask AI, profiles, Campus Pulse.

## Demo
Upload the three PDFs in `samples/`. Their dates are fixed around 15-23 December 2026.

## Prerequisites (Windows)
    winget install --id Git.Git -e
    winget install --id Python.Python.3.13 -e
    winget install --id OpenJS.NodeJS.LTS -e
Close and reopen PowerShell afterwards.

## Run (PowerShell, two windows, from the project folder)
Backend:

    cd backend
    py -3.13 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
    .\.venv\Scripts\python.exe local_server.py

Frontend:

    cd frontend
    npm.cmd ci
    npm.cmd run dev

Open http://localhost:5173. Calling the venv's python.exe and `npm.cmd` directly avoids
PowerShell's script execution policy errors.

## Debian 13
    sudo apt install -y git unzip python3 python3-venv nodejs npm
    cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt && .venv/bin/python local_server.py
    cd frontend && npm ci && npm run dev      # second terminal

## Test
    cd backend
    .\.venv\Scripts\python.exe -m pytest
    cd ..\frontend
    npm.cmd run build

See `docs/ARCHITECTURE.md` for the design, AWS permissions and costs.

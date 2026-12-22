# BidWise AI

### Self-Learning Proposal & RFP Intelligence Agent

<p align="center">
  **Transforming RFP documents into intelligent, requirement-driven business proposals.**
</p>

BidWise AI is an AI-powered Proposal and Request for Proposal (RFP) Intelligence Agent designed to simplify the proposal development process. It analyzes RFP documents, extracts important requirements, supports customized proposal generation, and learns from previous proposal outcomes using **Hindsight Persistent Memory**.

The platform aims to help organizations reduce manual effort, improve proposal quality, and make better decisions using insights from previous experiences.

---

## Table of Contents

- [Problem Statement](#problem-statement)
- [Our Solution](#our-solution)
- [Project Objectives](#project-objectives)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Key Features](#key-features)
- [Application Workflow](#application-workflow)
- [Screenshots](#screenshots)
- [Project Structure](#project-structure)
- [API Endpoints](#api-endpoints)
- [Installation and Setup](#installation-and-setup)
- [Team](#team)
- [Project Status](#project-status)
- [Future Enhancements](#future-enhancements)

---

## Problem Statement

Preparing business proposals manually is a time-consuming and complex process. Organizations must carefully review RFP documents, identify mandatory requirements, understand evaluation criteria, and prepare proposals that satisfy the client's expectations.

Additionally, organizations often fail to effectively use lessons from previous proposal wins and losses, resulting in repeated mistakes and missed opportunities.

## Our Solution

BidWise AI provides an intelligent solution that automates and improves the proposal preparation workflow.

The system:

1. Accepts RFP documents in PDF format.
2. Extracts and analyzes important requirements.
3. Identifies technical requirements, eligibility conditions, and evaluation criteria.
4. Supports AI-powered customized proposal generation.
5. Checks proposal coverage against RFP requirements.
6. Uses Hindsight Persistent Memory to recall previous experiences and lessons.
7. Supports learning from win/loss feedback.

## Project Objectives

- Automate the initial analysis of RFP documents.
- Reduce manual proposal preparation effort.
- Improve requirement identification and coverage.
- Generate structured and customized proposals.
- Maintain useful information from previous proposal outcomes.
- Support continuous improvement through persistent memory.

## System Architecture

BidWise AI follows a modular architecture connecting the frontend, backend, AI services, database, and persistent memory.

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[PDF Text Extraction]
    D --> E[RFP Requirement Analysis]
    E --> F[AI Proposal Generation]
    F --> G[Requirement Coverage Checking]
    G --> H[Proposal Output]
    C <--> I[Hindsight Persistent Memory]
    C <--> J[SQLite Database]
    K[Groq AI] <--> C
    H --> B
```

### Architecture Components

- **Frontend:** Provides the user interface for document upload, analysis, and proposal-related operations.
- **Backend:** Handles API requests, document processing, and application logic.
- **AI Engine:** Uses Groq-powered AI capabilities for intelligent processing and proposal assistance.
- **Persistent Memory:** Uses Hindsight to retain and recall useful information from previous interactions and proposal outcomes.
- **Database:** SQLite supports application data storage.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Styling | Tailwind CSS |
| Backend | Python |
| API Framework | FastAPI |
| AI Integration | Groq |
| Persistent Memory | Hindsight |
| Database | SQLite |
| PDF Processing | PyMuPDF |
| Version Control | Git and GitHub |

## Key Features

### 1. RFP Document Upload

Upload RFP documents in PDF format for automated processing.

### 2. Requirement Extraction

Extract important information such as:

- Technical requirements
- Mandatory requirements
- Vendor eligibility
- Evaluation criteria
- Submission details
- Important dates

### 3. AI-Powered Proposal Generation

Support the creation of structured business proposals based on extracted RFP requirements.

### 4. Requirement Coverage Checking

Help identify whether important RFP requirements are addressed in a proposal.

### 5. Hindsight Persistent Memory

Use persistent memory to recall relevant information and lessons from previous proposal experiences.

### 6. Win/Loss Feedback Learning

Use feedback from previous proposal outcomes to support improved future proposal preparation.

### 7. Proposal History

Provide a place to review previously generated proposals.

### 8. PDF Export

Support exporting proposal documents into PDF format.

## Application Workflow

1. The user uploads an RFP document.
2. The backend extracts text from the uploaded PDF.
3. The requirement extraction service identifies important RFP information.
4. The AI component supports proposal creation.
5. The system checks proposal coverage against identified requirements.
6. Hindsight memory provides relevant information from previous experiences.
7. The resulting proposal can be reviewed and exported.

##Screenshots
1.Dashboard
<img width="1600" height="850" alt="WhatsApp Image 2026-12-22 at 1 46 46 PM" src="https://github.com/user-attachments/assets/cc55449a-501d-41ec-8bec-2270f3ede0a6" />
2.Upload RFP
<img width="1600" height="850" alt="image" src="https://github.com/user-attachments/assets/567061c2-4287-4bcc-b1e1-4723ece0718d" />
3.RFP Analysis
<img width="1600" height="850" alt="image" src="https://github.com/user-attachments/assets/40aafd4d-4736-4dc5-9ccb-4c126b8eec9d" />
4.Proposal Generator
<img width="1600" height="850" alt="image" src="https://github.com/user-attachments/assets/612ad571-4224-421c-aad6-55da260fa9e4" />
5.Settings
<img width="1600" height="850" alt="image" src="https://github.com/user-attachments/assets/752a3cf3-89aa-461b-8da0-33b7d8b817f6" />
6.Actions
<img width="1600" height="850" alt="image" src="https://github.com/user-attachments/assets/a550e239-c51f-4ae5-8343-b8a127a38c70" />





## Project Structure

```text
BidWise-AI/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   └── App.jsx
│   ├── public/
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   │   ├── analysis.py
│   │   │   └── upload.py
│   │   ├── services/
│   │   │   ├── requirement_extractor.py
│   │   │   └── summary_generator.py
│   │   └── main.py
│   └── requirements.txt
│
├── screenshots/
│
└── README.md
```

*The structure above highlights the main project components; additional files and modules may exist.*

## API Endpoints

The FastAPI backend provides the following core endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome message |
| GET | `/health` | Backend health check |
| POST | `/api/upload-rfp` | Upload and extract PDF text |
| POST | `/api/upload-and-analyze` | Upload and analyze an RFP |
| POST | `/api/analyze-rfp` | Analyze extracted RFP text |
| POST | `/api/rfp-summary` | Generate an RFP summary |

Interactive API documentation is available through Swagger UI:

`http://127.0.0.1:8000/docs`

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Node.js and npm
- Git
- VS Code or another code editor

### 1. Clone the Repository

```bash
git clone https://github.com/Anjalireddy000/BidWise-AI.git
cd BidWise-AI
```

### 2. Backend Setup

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

### 3. Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local frontend URL displayed in the terminal.

### 4. Environment Configuration

Configure the required AI and persistent-memory credentials using the environment variables expected by the project. Keep API keys and secrets private. Never commit `.env` files containing credentials.

## Team

**BidWise AI – Six-Member Project Team**

Our team collaborated on frontend development, backend integration, AI-powered functionality, persistent memory integration, and overall application development.

## Project Status

**Under Development**

The core application structure, frontend/backend integration, PDF upload, and RFP analysis functionality are being developed and integrated. Additional functionality is being tested and refined.

## Future Enhancements

- More advanced AI-driven proposal customization.
- Improved requirement coverage and compliance scoring.
- Enhanced learning from historical proposal outcomes.
- Advanced proposal analytics and reporting.
- More document format support.
- Improved user experience and deployment.

---

## Conclusion

BidWise AI aims to transform traditional proposal preparation into an intelligent, memory-driven process.

By combining AI-powered RFP analysis, proposal generation, requirement coverage checking, and Hindsight Persistent Memory, the project aims to help organizations prepare better proposals and learn from previous experiences.

**BidWise AI – Analyze Smarter. Propose Better. Learn Continuously.**

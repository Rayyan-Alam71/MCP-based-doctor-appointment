# Doctor Appointment & Reporting Assistant - Full-Stack Application

This is a full-stack web application that implements a smart doctor appointment and reporting assistant using MCP (Model Context Protocol), FastAPI, React, and various APIs.

## Project Structure

```
dolbe_assignement/
├── backend/                  # FastAPI backend with MCP server
│   ├── README.md             # Backend-specific instructions (this file)
│   ├── main.py               # FastAPI application entry point
│   ├── mcp_client.py         # MCP client for connecting to services
│   ├── requirements.txt      # Python dependencies
│   └── ...                   # Other backend components to be implemented
│
└── frontend/                 # React frontend (to be implemented)
    └── README.md             # Frontend-specific instructions
```

## Assignment Overview

This project implements a doctor appointment and reporting assistant with two main scenarios:

### 1. Patient Appointment Scheduling
- Patients can book appointments with doctors using natural language
- Example: "I want to book an appointment with Dr. Ahuja tomorrow morning"
- The system checks doctor availability, schedules via Google Calendar, and sends email confirmations

### 2. Doctor Summary Report and Notification
- Doctors can get summary reports about their schedules and patient visits
- Examples: "How many patients visited yesterday?", "How many appointments do I have today?"
- Reports are sent via notification systems (Slack, WhatsApp, etc.) rather than email

## Technology Stack

### Backend
- **Framework**: FastAPI
- **Protocol**: Model Context Protocol (MCP)
- **Database**: PostgreSQL
- **LLM**: OpenAI GPT (or similar)
- **External APIs**: Google Calendar, Email Service (Gmail/SendGrid/Mailgun), Notification Service (Slack/WhatsApp/Firebase)

### Frontend
- **Framework**: React JS
- **State Management**: Context API or Redux (optional)
- **Styling**: CSS/Tailwind/Bootstrap (optional)

## Getting Started

### Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   # or
   uv sync
   ```

3. Create a `.env` file based on the requirements:
   ```env
   DATABASE_URL=postgresql://user:password@host:port/database
   OPENAI_API_KEY=your_openai_api_key
   GOOGLE_CALENDAR_CREDENTIALS=path_to_google_credentials.json
   EMAIL_SERVICE_PROVIDER=gmail|sendgrid|mailgun
   EMAIL_SERVICE_CREDENTIALS=...
   NOTIFICATION_SERVICE=slack|whatsapp|firebase
   NOTIFICATION_SERVICE_CREDENTIALS=...
   ```

4. Start the MCP server:
   ```bash
   python main.py
   # or
   uvicorn main:app --reload
   ```

### Frontend Setup
(To be implemented)
```bash
cd frontend
npm install
npm start
```

## Implementation Guidelines

### Backend (MCP Server Focus)
The backend should primarily focus on implementing an **MCP Server** that exposes:
- **Tools** for appointment scheduling, checking availability, sending notifications, etc.
- **Resources** for accessing doctor profiles, patient histories, clinic statistics
- **Prompts** for guiding the LLM in appointment booking and reporting conversations

The existing `mcp_client.py` shows how to connect to MCP servers, but for this assignment, you need to implement the MCP server itself that others can connect to.

### Frontend
The frontend should provide:
- A chat interface for patients to book appointments
- A dashboard for doctors to view reports and notifications
- Authentication for patient/doctor roles (bonus feature)
- Conversation history tracking (bonus feature)

## Evaluation Criteria

Your solution will be evaluated on:
1. Understanding of MCP architecture (Client-Server-Tool/Prompt/Resource)
2. LLM-driven workflow orchestration capabilities
3. API integration skills (especially asynchronous logic)
4. Full-stack fluency (React ↔ FastAPI ↔ DB/APIs)
5. Code readability, scalability, and agentic design

## Bonus Features
- Simple role-based login (patient vs. doctor)
- LLM-powered auto-rescheduling when doctor is unavailable
- Prompt history tracking

## License
This project is for educational purposes as part of a Full-Stack Developer Intern Assignment.
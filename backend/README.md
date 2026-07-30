# Doctor Appointment & Reporting Assistant - Backend

This is the backend component of the Doctor Appointment and Reporting Assistant, built with FastAPI and MCP (Model Context Protocol).

## Overview

The backend serves as an MCP server that exposes tools and resources for:
1. **Doctor Appointment Scheduling** - Allow patients to book appointments with doctors via natural language
2. **Doctor Reporting & Notifications** - Provide doctors with summary reports and notifications about their schedules and patient visits

## Technology Stack

- **Framework**: FastAPI
- **Protocol**: Model Context Protocol (MCP) using `mcp` and `langchain-mcp-adapters`
- **Database**: PostgreSQL (via `postgres-mcp`)
- **LLM**: OpenAI GPT (via `langchain-openai`)
- **Environment**: Python 3.12+
- **Additional**: 
  - `langgraph` for agent workflows
  - `python-dotenv` for environment management
  - `uvicorn` for ASGI server

## Current Implementation Status

The backend currently includes:
- ✅ FastAPI application setup (`main.py`)
- ✅ MCP client implementation (`mcp_client.py`) for connecting to PostgreSQL and other MCP servers
- ❌ Doctor appointment scheduling tools/resources
- ❌ Doctor reporting and notification tools/resources
- ❌ LLM agent integration for natural language processing
- ❌ Database schema for doctors, patients, appointments
- ❌ Integration with Google Calendar API
- ❌ Integration with email service (Gmail/SendGrid/Mailgun)
- ❌ Notification system for doctors (Slack/WhatsApp/etc.)

## Required Implementation

To complete this assignment, you need to implement the following components in the backend:

### 1. Database Models
Create SQLAlchemy models for:
- **Doctors** (id, name, specialty, contact_info, etc.)
- **Patients** (id, name, contact_info, etc.)
- **Appointments** (id, doctor_id, patient_id, appointment_time, status, symptoms, notes, etc.)

### 2. MCP Server Implementation
Instead of just an MCP client, you need to implement an **MCP Server** that exposes:

#### Tools (for LLM to call):
- `check_doctor_availability(doctor_id, date, time_range)` - Check available slots
- `schedule_appointment(doctor_id, patient_id, appointment_time, symptoms)` - Book appointment
- `get_doctor_schedule(doctor_id, date_range)` - Get doctor's schedule
- `get_patient_visits(patient_id, date_range)` - Get patient visit history
- `get_doctor_stats(doctor_id, time_period)` - Get statistics (patients today/yesterday, fever cases, etc.)
- `send_appointment_confirmation(patient_email, appointment_details)` - Send email confirmation
- `send_doctor_notification(doctor_id, report_type, period)` - Send notification to doctor

#### Resources (for LLM to read):
- `doctor://{doctor_id}/profile` - Doctor profile information
- `doctor://{doctor_id}/schedule/{date}` - Doctor's schedule for specific date
- `patient://{patient_id}/history` - Patient visit history
- `clinic://stats/{doctor_id}/{period}` - Clinic statistics

#### Prompts (for LLM to use):
- `appointment_scheduling_prompt` - Guide LLM for appointment booking conversations
- `doctor_reporting_prompt` - Guide LLM for generating doctor reports
- `notification_prompt` - Guide LLM for creating notification messages

### 3. LLM Agent Integration
Create a LangGraph agent that:
- Uses MCP tools to interact with the database and external services
- Processes natural language requests from patients and doctors
- Maintains conversation context for multi-turn interactions
- Handles appointment booking workflows
- Generates doctor reports and notifications

### 4. External API Integrations
- **Google Calendar API**: For scheduling appointments in doctors' calendars
- **Email Service** (Gmail/SendGrid/Mailgun): For sending appointment confirmations to patients
- **Notification Service** (Slack/WhatsApp/Firebase): For sending reports to doctors

### 5. API Endpoints
While the primary interface is through MCP, you may also want to expose:
- REST endpoints for frontend integration
- Health check endpoints
- Admin endpoints for setup/configuration

## Environment Variables

Copy `.env.example` to `.env` and fill in:

```env
DATABASE_URL=postgresql://user:password@host:port/database
OPENAI_API_KEY=your_openai_api_key
GOOGLE_CALENDAR_CREDENTIALS=path_to_google_credentials.json
EMAIL_SERVICE_PROVIDER=gmail|sendgrid|mailgun
EMAIL_SERVICE_CREDENTIALS=...
NOTIFICATION_SERVICE=slack|whatsapp|firebase
NOTIFICATION_SERVICE_CREDENTIALS=...
```

## Running the Backend

1. Install dependencies:
```bash
pip install -r requirements.txt
# or
uv sync
```

2. Set up environment variables in `.env`

3. Initialize the database (run migrations if needed)

4. Start the MCP server:
```bash
python main.py
# or
uvicorn main:app --reload
```

## MCP Server Details

The MCP server should be accessible at:
- **Transport**: HTTP (default port 8000) or STDIO
- **Endpoint**: `/mcp` (for HTTP transport)

The LLM agent (whether in this backend or a separate frontend/backend) will connect to this MCP server to discover and use the available tools, resources, and prompts.

## Implementation Approach

1. **Start with MCP Server Setup**: Implement the MCP server using `fastapi-mcp` or similar
2. **Define Database Models**: Create SQLAlchemy models for doctors, patients, appointments
3. **Implement MCP Tools**: Create the core functionality for appointment scheduling and reporting
4. **Add External API Integrations**: Connect to Google Calendar, email service, and notification service
5. **Create LLM Agent**: Build a LangGraph agent that uses the MCP tools
6. **Add API Endpoints** (optional): For direct frontend communication if needed
7. **Test Thoroughly**: Ensure multi-turn conversations work properly

## Folder Structure Suggestion

```
backend/
├── main.py                 # FastAPI app entry point
├── mcp_client.py           # Existing MCP client (may need to adapt or replace)
├── models.py               # SQLAlchemy models
├── database.py             # Database connection/session management
├── mcp_server.py           # MCP server implementation
├── tools/                  # MCP tools implementation
│   ├── appointment_tools.py
│   ├── reporting_tools.py
│   ├── notification_tools.py
│   └── calendar_tools.py
├── resources/              # MCP resources implementation
│   ├── doctor_resources.py
│   ├── patient_resources.py
│   └── clinic_resources.py
├── prompts/                # MCP prompts implementation
│   ├── appointment_prompt.py
│   ├── reporting_prompt.py
│   └── notification_prompt.py
├── agent/                  # LLM agent implementation
│   └── appointment_agent.py
├── integrations/           # External API integrations
│   ├── google_calendar.py
│   ├── email_service.py
│   └── notification_service.py
├── utils/                  # Utility functions
└── requirements.txt        # Python dependencies
```

## Evaluation Criteria

Your implementation will be evaluated on:
1. **MCP Architecture Understanding**: Proper implementation of MCP server/client pattern
2. **LLM-Driven Workflow Orchestration**: Effective use of LLM to orchestrate tools and resources
3. **API Integration Skill**: Proper integration with Google Calendar, email, and notification services
4. **Full-Stack Fluency**: Coherence between backend and frontend (when implemented)
5. **Code Readability & Scalability**: Clean, maintainable, and extensible code
6. **Agentic Design**: Clear separation of concerns and proper tool/resource/prompt separation

## References

- [Model Context Protocol (MCP)](https://modelcontextprotocol.io/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangChain MCP Adapters](https://github.com/langchain-ai/langchain-mcp-adapters)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Google Calendar API](https://developers.google.com/calendar/api)
- [PostgreSQL MCP Server](https://github.com/modelcontextprotocol/postgres-mcp)
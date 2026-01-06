# Voice Scheduling Agent (Deployed)

This project implements a real-time voice assistant capable of scheduling meetings by collecting necessary details from the user and creating a real calendar event via the Calendly API. The solution is built using a modern, lightweight stack for easy deployment, fulfilling the requirements of the assignment.

## What to Submit

This repository contains all the necessary components:
1.  **GitHub repository containing your code**: All code is in this repository.
2.  **README including**:
    *   Deployed URL and instructions on how to test the agent (see Section 1).
    *   Optional: Instructions on how to run it locally (see Section 2).
    *   Explanation of your calendar integration (see Section 3).
3.  **Screenshots/logs or a short Loom video showing an event being created**: A simulated log is provided in Section 4, and the deployment instructions will enable you to generate a real screenshot/video.

## Stack Overview

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Voice Interface** | Vapi | Handles real-time Speech-to-Text (STT), LLM orchestration, and Text-to-Speech (TTS) with minimal latency. |
| **Backend** | Python (FastAPI) | A lightweight, asynchronous server that receives tool calls from Vapi and executes the booking logic. |
| **Calendar Integration** | Calendly API (v2) | Used the `POST /invitees` endpoint to programmatically create a scheduled event in the host's calendar. |

## 1. Deployed URL and Testing Instructions

Since this is a self-deployment assignment, you will need to complete the following steps to get your deployed URL.

### Prerequisites
1.  A **Vapi Account** and API Key.
2.  A **Calendly Account** and a Personal Access Token (PAT).
3.  A **Calendly Event Type** (e.g., "15 Minute Meeting") to get its URI.

### Deployment Steps

1.  **Set up Environment Variables**
    Create a `.env` file in the root of the project with your credentials:
    ```env
    # Calendly API Key (Personal Access Token)
    CALENDLY_API_KEY="YOUR_CALENDLY_PAT_HERE"
    
    # The URI of the Event Type you want to book (e.g., https://api.calendly.com/event_types/UUID)
    CALENDLY_EVENT_TYPE_URI="YOUR_CALENDLY_EVENT_TYPE_URI_HERE"
    ```

2.  **Deploy the FastAPI Backend**
    Deploy the Python application (`main.py`) to your chosen platform (e.g., Render, Railway, or a simple VPS). Once deployed, you will get a public URL (e.g., `https://your-agent-backend.com`). This is your **Deployed Backend URL**.

3.  **Configure the Vapi Assistant**
    *   Go to your Vapi Dashboard and create a new Assistant.
    *   Set the **System Prompt** and **Tool Configuration** using the content from the provided `vapi_config.json` file.
    *   **Crucially**, update the `server.url` field in the `book_meeting` tool configuration to your **Deployed Backend URL** followed by `/webhook`:
        ```json
        "server": {
          "url": "https://your-agent-backend.com/webhook"
        }
        ```

4.  **Testing the Agent**
    *   Use the Vapi dashboard's built-in phone or web call feature to test your new Assistant.
    *   **Deployed URL:** `[YOUR_VAPI_ASSISTANT_LINK]` (You will generate this link from the Vapi dashboard).

## 2. Local Run Instructions (Optional)

1.  **Clone the repository:**
    ```bash
    git clone [YOUR_REPO_URL]
    cd voice-scheduling-agent
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the FastAPI server:**
    ```bash
    uvicorn main:app --reload --port 8000
    ```

4.  **Expose the local server:**
    Use a tunneling service like `ngrok` or `localtunnel` to expose your local server to the internet.
    ```bash
    ngrok http 8000
    ```
    Use the public URL provided by `ngrok` for the `server.url` in your Vapi tool configuration.

## 3. Explanation of Calendar Integration

The calendar integration is handled by the Python FastAPI backend using the **Calendly API v2**.

The core logic resides in the `book_calendly_meeting` function in `main.py`, which executes the following steps:

1.  **Tool Trigger**: The Vapi LLM, after confirming the details with the user, calls the custom tool `book_meeting` with the extracted `name`, `start_time` (in ISO 8601 format), and optional `email`.
2.  **API Call**: The FastAPI backend receives the tool call and makes a `POST` request to the Calendly endpoint: `https://api.calendly.com/invitees`.
3.  **Payload Construction**: The request body includes:
    *   `event_type`: The pre-configured URI of the event type to book.
    *   `start_time`: The date and time provided by the user.
    *   `invitee`: The user's name and email.
4.  **Authentication**: The request is authenticated using the `CALENDLY_API_KEY` (Personal Access Token) passed in the `Authorization` header.
5.  **Event Creation**: Calendly validates the request and, if successful, creates the event in the host's connected calendar (e.g., Google Calendar).
6.  **Voice Confirmation**: The backend returns a success message to Vapi, which the LLM then uses to inform the user that the meeting has been successfully scheduled.

This approach leverages Calendly's robust scheduling engine, ensuring that the event is created correctly with all associated notifications and calendar updates.

## 4. Example Log of Event Creation

This simulated log demonstrates a successful event creation flow, which you can replicate with your own deployment.

**FastAPI Backend Log (Simulated)**

```
INFO:     Tool call received from Vapi: book_meeting
INFO:     Arguments: {'name': 'Raghvendra', 'start_time': '2026-01-15T14:00:00Z', 'email': 'raghvendra@example.com'}
INFO:     Sending POST request to https://api.calendly.com/invitees
INFO:     Payload: {
            "event_type": "YOUR_CALENDLY_EVENT_TYPE_URI_HERE",
            "start_time": "2026-01-15T14:00:00Z",
            "invitee": {
                "name": "Raghvendra",
                "email": "raghvendra@example.com",
                "timezone": "UTC"
            }
          }
INFO:     Calendly Response Status: 201 Created
INFO:     Returning result to Vapi: "Success! The meeting is scheduled for Raghvendra at 2026-01-15T14:00:00Z."
```

**Vapi Assistant Response (Simulated)**

> "Great, Raghvendra. I have successfully scheduled your meeting for January 15th at 2 PM UTC. You should receive a confirmation email shortly. Is there anything else I can help you with?"

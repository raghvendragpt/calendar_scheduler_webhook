import os
import httpx
from fastapi import FastAPI, Request
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# Configuration
CALENDLY_API_KEY = os.getenv("CALENDLY_API_KEY")
CALENDLY_EVENT_TYPE_URI = os.getenv("CALENDLY_EVENT_TYPE_URI")
CALENDLY_API_BASE = "https://api.calendly.com"

@app.get("/")
async def root():
    return {"status": "online", "message": "Voice Scheduling Agent Backend"}

@app.post("/webhook")
async def vapi_webhook(request: Request):
    data = await request.json()
    # print(data)
    
    message = data.get("message", {})
    if message.get("type") != "tool-calls":
        return {"status": "ignored", "type": message.get("type")}
    
    tool_calls = message.get("toolCallList", [])
    results = []
    
    for tool_call in tool_calls:
        function = tool_call.get("function")
        if function.get("name") == "book_calendly_meeting":
            args = function.get("arguments", {})
            result = await book_calendly_meeting(args)
            results.append({
                "toolCallId": tool_call.get("id"),
                "result": result
            })
        elif function.get("name") == "get_calendly_available_times":
            args = function.get("arguments", {})
            result = await get_calendly_available_times(args)
            results.append({
                "toolCallId": tool_call.get("id"),
                "result": result
            })
            
    return {"results": results}




async def book_calendly_meeting(args: dict):
    """
    Books a Calendly meeting via the Scheduled Events API.
    Expected args: name, email, start_time (ISO8601 UTC)
    """

    name = args.get("name", "Unknown User")
    email = args.get("email")
    start_time = args.get("start_time")

    if not start_time:
        return "Error: I couldn't understand the date and time. Please try again."
    if not email:
        return "Please provide correct email"

    headers = {
        "Authorization": f"Bearer {CALENDLY_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "event_type": CALENDLY_EVENT_TYPE_URI,
        "start_time": start_time,  # must match an available slot EXACTLY
        "invitee": {
            "name": name,
            "email": email,
            "timezone": "UTC"
        },
        "location": {
            "kind": "google_conference"
        }
    }
    print(payload)

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{CALENDLY_API_BASE}/invitees",
                headers=headers,
                json=payload,
                timeout=30
            )
            print(response)

        if response.status_code == 201:
            data = response.json()
            event_link = data["resource"]["uri"]
            return f"✅ Success! The meeting is scheduled for {name} at {start_time}.\nEvent link: {event_link}"

        else:
            res_json = response.json()
            error_msg = res_json.get("message", "Unknown error")

            # include details if available
            details = res_json.get("details", [])
            if details:
                detail_messages = "; ".join([d.get("message", "") for d in details])
                error_msg += f" — {detail_messages}"

            return f"⚠️ Calendly returned an error: {error_msg}"

    except Exception as e:
        return f"System error: {str(e)}"



async def get_calendly_available_times(args: dict):
    """
    Fetches available time slots for the configured Calendly event type.
    Expected args: start_time (ISO8601 UTC), end_time (ISO8601 UTC)
    Returns a list of available slots with scheduling URLs.
    """

    headers = {
        "Authorization": f"Bearer {CALENDLY_API_KEY}",
        "Content-Type": "application/json"
    }
    
    start_time = args.get("start_time")
    end_time = args.get("end_time")

    if not start_time and end_time:
        return "Provide start_time and end_time in "
    
    params = {
        "event_type": CALENDLY_EVENT_TYPE_URI,
        "start_time": start_time,   # window start (UTC)
        "end_time": end_time,     # window end (max 31 days window)
        "timezone": "UTC"
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{CALENDLY_API_BASE}/event_type_available_times",
                headers=headers,
                params=params,
                timeout=30
            )

        if response.status_code == 200:
            data = response.json()
            slots = data.get("collection", [])

            if not slots:
                return "No available time slots were found in the given window."

            # Make it readable
            formatted = [
                {
                    "start_time": s["start_time"],
                    "status": s.get("status")
                }
                for s in slots
            ]

            return {
                "context": "Below are the slots in UTC",
                "slots": formatted
                }

        else:
            res_json = response.json()
            error_msg = res_json.get("message", "Unknown error")
            return f"Calendly returned an error: {error_msg}"

    except Exception as e:
        return f"System error: {str(e)}"



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

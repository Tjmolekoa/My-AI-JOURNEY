# Day 6 - Give your Agent More tools
import os
import json
import urllib.request
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# ---Your Day 4 Tools (same as before) ---
def get_current_time():
    """Returns the current date and time. """
    now = datetime.now()
    return f"The time right now is {now.strftime('%H:%M on %A, %d %B %Y')}"

def calculator(first_number: float, second_number: float, operation: str):
    """Does maths. operation must be add, subtract, multiply, or divide."""
    if operation == "add":
        return str(first_number + second_number)
    if operation == "subtract":
        return str(first_number - second_number)
    if operation == "multiply":
        return str(first_number * second_number)
    if operation == "divide":
        if second_number == 0:
            return "Cannot divide by zero"
        return str(first_number / second_number)
    return "unknown operation"

def search_wikipedia(topic: str):
    """Searches Wikipedia for a topic and returns a summary."""
    try:
        topic_clean = topic.replace(" ","_")
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{topic_clean}"
        req = urllib.request.Request(url, headers={"user-Agent": "MyAIAgent/1.0"})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read())
            return data.get("extract", "No summary found")[:1500]
    except Exception as e:
        return f"Could not find {topic}: {e}"

def get_weather(city: str):
    """Gets the current weather for a city using wttr.in."""
    try:
        city_clean = city.replace(" ", "+")
        url = f"https://wttr.in/{city_clean}?format=%1:+%C+%t,+feels+like+%f,+humidity+%h,+wind+%w"
        req = urllib.request.Request(url, headers={"user-Agent": "curl"})
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.read().decode().strip()
    except Exception as e:
        return f"Could not get weather for {city}: {e}"

# --- Website Setup ---
st.set_page_config(page_title="Thoriso's Agent", page_icon="🤖")
st.title("🤖 Thoriso's Agent")
st.caption("Day 6 - From Hammanskraal to the world. Ask me maths, time, or Wikipedia.")

# --- Memory for Website ---
# This is Day 4 memory, but for streamlit. It survives page refreshes.
if "chat" not in st.session_state:
    st.session_state.chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction="You are Thoriso's personal assistant from Hammanskraal. You are helpful, funny, and use a bit of local flavour. Remember what Thoriso tells you in this conversation.",
            tools=[get_current_time, calculator, search_wikipedia, get_weather],
        ),
    )
    st.session_state.messages = []

# Show old messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat box at the bottom
prompt = st.chat_input("Ask your agent... e.g What is 347 * 898?")

if prompt:
    # Show your message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get agent reply
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = st.session_state.chat.send_message(prompt)
                reply = response.text
            except Exception as e:
                reply = f"Google is busy / quota hit again. Wait a bit and try again.\n\nError: {e}"
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
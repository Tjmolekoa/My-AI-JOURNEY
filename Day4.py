# Day 4 - Agent With MEMORY + Wikipedia Search
import os
import time
import urllib.request
import json
from datetime import datetime
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

print("Day 4 Agent is waking up... I remember things now!")

# --- TOOLS ---
def get_current_time():
    """Tells the current time in South Africa"""
    now = datetime.now()
    return f"The time right now is {now.strftime('%H:%M on %A, %d %B %Y')}"

def calculator(first_number: float, second_number: float, operation: str):
    """Does maths. operation can be add, subtract, multiply, divide"""
    if operation == "add":
        return str(first_number + second_number)
    if operation == "subtract":
        return str(first_number - second_number)
    if operation == "multiply":
        return str(first_number * second_number)
    if operation == "divide":
        return str(first_number / second_number)
    return "I don't know that operation"

def search_wikipedia(topic: str):
    """Searches Wikipedia for a topic and returns a short summery"""
    try:
        topic = topic.replace(" ", "_")
        url = f"http://en.wikipedia.org/api/rest_v1/page/summery/{topic}"
        req = urllib.request.Request(url,headers={"user-Agent": "MyAIAgent/1.0"})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read())
            return data.get("extract", "No summery found")[:1000]
    except Exception as e:
        return f"Could not find wikipedia page for {topic}: {e}"

# --- CREATE CHAT WITH MEMORY ---
# This chat object REMEMBERS the whole conversation!
chat = client.chats.create(
    model="gemini-3.8-flash",
    config=types.GenerateContentConfig(
        tools=[get_current_time, calculator, search_wikipedia],
        system_instruction="You are Thoriso's personal assistant from Hammanskraal. You are helpful, funny, and you speak like a friend. Remember what Thoriso tells you. Use tools when you need real facts or maths."

    )
)

print("\nType 'quit' to stop. Let's chat!")
print("Try: My name is Thoriso, what is 347 * 893?, Who is Nelson Mandela?, What is my name?\n")

# ---CHAT LOOP - THIS IS THE MEMORY PART ---
while True:
    question = input("you: ")
    if question.lower() in ["quit", "exit", "bye"]:
        print("Agent: Sharp sharp, see you tommorrow for Day5!")
        break

    for attempt in range(5):
        try:
            response = chat.send_message(question)
            print(f"\nAgent: {response.text}\n")
            break
        except Exception as e:
            print(f"Google is busy, waiting 10 seconds... {e}")
            time.sleep(10)
# Day 3 - My First AGENT (Final fixed version)
import os
import time
from datetime import datetime
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

print("My Agent is waking up...")

def get_current_time():
    """Tells the current time in South Africa"""
    now = datetime.now()
    return f"The time right now is {now.strftime('%H:%M on %A, %d %B %Y')}"

def calculator(first_number: float, second_number: float, operation: str):
    """Does maths.operation can be add, subtract, multiply, divide"""
    if operation == "add":
        return str(first_number + second_number)
    if operation == "subtract":
        return str(first_number - second_number)
    if operation == "multiply":
        return str(first_number * second_number)
    if operation == "divide":
        return str(first_number / second_number)
    return "I don't Know that operation"

question = input("Ask your Agent anything (try: What time is it? or what is 45 * 89?): ")

# --- CREATE A CHAT WITH TOOLS ---
chat = client.chats.create(
    model="gemini-3.8-flash",
    config=types.GenerateContentConfig(
        tools=[get_current_time, calculator]
    )
)

for attempt in range(5):
    try:
        print(f"\nAgent is thinking... Attempt {attempt + 1}/5")
        response = chat.send_message(question)
        print("\n--- AGENT SAYS ---\n")
        print(response.text)
        break
    except Exception as e:
        print(f"Google is busy, waiting 10 seconds... {e}")
        time.sleep(10)
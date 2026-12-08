
import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

for attempt in range(3):
    try:
        print(f"Attempt {attempt + 1}...")

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents="Explain what a RAG chatbot is in two sentences."
        )

        print("\nGemini response:")
        print(response.text)
        break

    except errors.ServerError as e:
        print("Gemini server is busy:", e)

        if attempt < 2:
            print("Retrying in 5 seconds...")
            time.sleep(5)

    except Exception as e:
        print("Error:", e)
        break

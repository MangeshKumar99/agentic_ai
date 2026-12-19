from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = OpenAI(
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

response = client.chat.completions.create(
    model="gemini-3.8-flash",
    messages=[
        { "role":"user", "content": [
            {"type":"text", "text":"List down all the words in a crossword"},
            {"type":"image_url","image_url": {
                "url": "https://images.pexels.com/photos/11081429/pexels-photo-11081429.jpeg"
            }}
        ]}
    ]
)

print(response.choices[0].message.content)
import speech_recognition as sr
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = OpenAI(
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

def main():

    # Create recognizer
    recognizer = sr.Recognizer()

    # Access microphone
    with sr.Microphone() as source:

        print("Listening... Speak something")

        # Adjust for background noise
        recognizer.adjust_for_ambient_noise(source)

        # Capture audio
        audio = recognizer.listen(source)

    try:
        # Convert speech into text
        text = recognizer.recognize_google(audio)
        SYSTEM_PROMPT = """
            You are a friendly AI Voice Assistant.
            - Understand user intent.
            - Use tools when necessary.
            - Ask questions if unclear.
            - Keep responses short and natural.
            - Never assume an action succeeded without tool confirmation.
            """
        response = client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[
                {"role":"system", "content": SYSTEM_PROMPT},
                {"role":"user", "content": text}
            ]
        )
        print(response.choices[0].message.content)

    except sr.UnknownValueError:
        print("Could not understand audio")

    except sr.RequestError as e:
        print("API Error:", e)

main()

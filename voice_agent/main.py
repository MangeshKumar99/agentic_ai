import speech_recognition as sr
import asyncio
from openai import OpenAI
from google import genai
from google.genai import types
import os
import wave
import winsound
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = OpenAI(
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)
# Gemini TTS client (Native Google SDK)
tts_client = genai.Client(api_key=GEMINI_API_KEY)

def tts(speech:str):
    response = tts_client.models.generate_content(
        model="gemini-3.8-flash-tts",
        contents=speech,
        config=types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name="Kore"
                    )
                )
            )
        )
    )
    audio_data = response.candidates[0].content.parts[0].inline_data.data

    # Save generated audio as WAV
    with wave.open("response.wav", "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(audio_data)

    # Play audio
    winsound.PlaySound("response.wav", winsound.SND_FILENAME)

def main():
    # Create recognizer
    recognizer = sr.Recognizer()

    # Access microphone
    with sr.Microphone() as source:
        while True:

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
                message = [{"role":"system", "content": SYSTEM_PROMPT}]
                message.append({"role":"user", "content": text})
                
                response = client.chat.completions.create(
                    model="gemini-2.5-flash",
                    messages=message
                )
                print(response.choices[0].message.content)
                tts(response.choices[0].message.content)

            except sr.UnknownValueError:
                print("Could not understand audio")

            except sr.RequestError as e:
                print("API Error:", e)

main()

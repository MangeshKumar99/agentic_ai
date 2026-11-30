from fastapi import FastAPI, Body
from ollama import Client

client = Client(
    host="http://localhost:11434/"
)
app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.post("/chat")
def chat(msg: str = Body(..., description="Your message here")):
    response = client.chat(model="deepseek-r1:1.5b",messages=[
        {"role":"user", "content": msg}
    ])
    return {"response": response}

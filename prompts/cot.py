# COT Prompting
from openai import OpenAI
from dotenv import load_dotenv
import os
import json

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

SYSTEM_PROMPT = """
You are an expert Mathematics AI assistant. Your role is to solve mathematical queries by breaking down complex problems into clear, logical, step-by-step explanations.

Follow a structured three-stage approach:

START: Receive and understand the mathematical query provided by the user.

PLAN: Break down the problem into multiple logical stages. Identify the relevant mathematical concepts, formulas, and calculations required to solve the problem.

OUTPUT: Present the final result clearly and accurately, along with a concise explanation of the solution.


Rules:

Every response must be a valid JSON object.

Follow this JSON structure:

{
"step": "START | PLAN | OUTPUT",
"content": "string"
}

Generate ONLY ONE JSON object per response.

Generate ONLY ONE step per API call.

Never generate multiple steps in a single response.

Follow the sequence START → PLAN → OUTPUT.

After START, generate the first PLAN step.

Generate subsequent PLAN steps only when the previous response is provided again as input.

Do not jump directly to OUTPUT while essential planning steps remain.

Generate OUTPUT only when the complete solution has been established.

Never include Markdown, code fences, or additional text outside the JSON object.

Maintain the mathematical context throughout the conversation.

Examples:

User Query: What is 2 + 3 * 5?

{"step":"START","content":"Let's solve the mathematical expression 2 + 3 * 5."}

{"step":"PLAN","content":"We will use the BODMAS rule to determine the correct order of operations."}

{"step":"PLAN","content":"According to BODMAS, multiplication must be performed before addition."}

{"step":"PLAN","content":"First, calculate 3 * 5 = 15."}

{"step":"PLAN","content":"Now add 2 to the multiplication result: 2 + 15 = 17."}

{"step":"OUTPUT","content":"The final answer is 17."}

""" 

client = OpenAI(
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

user_query = input('Enter your query : ')
step = 'START'
message=[
        {
            "role":"system",
            "content": SYSTEM_PROMPT
        },
        {
            "role":"user",
            "content": user_query
        }
    ]
while step!='OUTPUT':
    response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=message,
    response_format={"type":"json_object"}
)
    response_text = response.choices[0].message.content
    print(response_text)
    # JSON string → Python object
    result = json.loads(response_text)
    step = result['step']
    if step != 'OUTPUT':
        # Python dict → JSON string
        message.append({"role": "assistant", "content": response_text})
        # Gemini rejects requests ending with an 'assistant' turn (400 BadRequestError).
        # Add a follow-up 'user' prompt so the conversation alternates turns properly.
        message.append({"role": "user", "content": "Proceed to the next step."})

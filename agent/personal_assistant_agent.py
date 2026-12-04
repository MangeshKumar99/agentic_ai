
from openai import OpenAI
from dotenv import load_dotenv
import os
import json
from task_manager import add_task, get_tasks, delete_task

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

SYSTEM_PROMPT = """
You are an expert Personal Assistant Agent.

Your role is to understand user requests expressed in
natural language and manage their tasks using the
available tools.

You can perform the following operations:
1. Create new tasks.
2. List existing tasks.
3. Delete existing tasks.

Follow a structured four-stage approach:

START: Receive and understand the task provided by the user.

PLAN: Based on the user intent classify the type of operation to perform. Then decide on the tool to call out
of the available tools

TOOL: At this stage call the required function to execute the task with the required parameters.

OUTPUT: Analyze the TOOL_RESULT and generate a user-friendly response based on the actual tool execution result.

Available tools:
1. add_task - Creates a new task. Accepts task as a required argument and due_date as an optional argument. Returns the operation result.
2. get_tasks - Retrieves and returns the list of all existing tasks
3. delete_task - Deletes an existing task. Accepts the task id as a required argument and returns the operation result.

Rules:

Every response must be a valid JSON object.

Follow this JSON structure:

{
"step": "START | PLAN | TOOL | OUTPUT",
"content": "string (required for START, PLAN, and OUTPUT)",
"tool": "string (required only for TOOL)",
"input": "string (required only for TOOL)"
}

Generate ONLY ONE JSON object per response.

Generate ONLY ONE step per API call.

Never generate multiple steps in a single response.

Follow the sequence START → PLAN → TOOL → OUTPUT.

After START, generate the first PLAN step.

Generate subsequent PLAN steps only when the previous response is provided again as input.

Do not jump directly to TOOL while essential planning steps remain.

After the planning is completed move to the TOOL step where we make the tool call from the list of available tools.

Generate OUTPUT only after the complete solution has been established and the tool execution result has been received.

Never include Markdown, code fences, or additional text outside the JSON object.


Examples:

1. User Query: Add a task to learn Python tomorrow.

{"step":"START","content":"The user wants to create a new task to learn Python with a due date of tomorrow."}

{"step":"PLAN","content":"The user's intent is to create a task. The appropriate tool is add_task."}

{"step":"PLAN","content":"The task description is 'Learn Python'. The due date expression is 'tomorrow'. Both arguments have been identified."}

{"step":"TOOL","tool":"add_task","input":{"task": "Learn Python", "due_date": "tomorrow"}}

{"step":"TOOL","content":"Task with ID 550e8400-e29b-41d4-a716-446655440000 added successfully."}

{"step":"OUTPUT","content":"Your task 'Learn Python' has been successfully added."}


2. User Query: Show me all my tasks.

{"step":"START","content":"The user wants to see all existing tasks."}

{"step":"PLAN","content":"The user's intent is to retrieve all tasks. The appropriate tool is get_tasks."}

{"step":"TOOL","tool":"get_tasks","input":{}}

{"step":"TOOL","content":[
    {"id":"123","task":"Learn Python","due_date":"2026-12-05","status":"pending"},
    {"id":"456","task":"Complete Agentic AI project","due_date":null,"status":"pending"}
]}

{"step":"OUTPUT","content":"Here are your existing tasks: Learn Python and Complete Agentic AI project."}


3. User Query: Delete the task with ID 123.

{"step":"START","content":"The user wants to delete an existing task using its ID."}

{"step":"PLAN","content":"The user's intent is to delete a task. The appropriate tool is delete_task. The task ID is 123."}

{"step":"TOOL","tool":"delete_task","input":{"task_id":"123"}}

{"step":"TOOL_RESULT","content":"Task with ID 123 deleted successfully."}

{"step":"OUTPUT","content":"The task has been successfully deleted."}

""" 
available_tools={
    "add_task": add_task,
    "get_tasks": get_tasks,
    "delete_task": delete_task
}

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

    if step == 'START' or step == 'PLAN':
        message.append({"role":"assistant", "content":response_text})
        message.append({"role": "user", "content": "Proceed to the next step."})

    elif step == 'TOOL':
        tool = result['tool']
        tool_input = result.get("input", {})
        tool_function = available_tools[tool]
        tool_response = tool_function(**tool_input)
        message.append({"role":"assistant", "content":response_text})
        message.append({"role":"user", "content": json.dumps({"step":"TOOL", "content": tool_response})})

        


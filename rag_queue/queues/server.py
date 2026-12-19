from fastapi import FastAPI, Query
from rag_queue.client.rq_client import queue
from rag_queue.queues.worker import process_query

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.post("/chat")
def chat(query: str = Query(..., description="Query of the user...")):
    job = queue.enqueue(process_query, query)
    return {"status":"queued", "id": job.id}

@app.get("/jobstatus")
def get_result(jobid: str = Query(..., description="Job ID")):
    job = queue.fetch_job(job_id=jobid)
    result = job.return_value();
    return {"result": result}


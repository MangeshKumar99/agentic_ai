from redis import Redis
from rq import Queue

redis_conn = Redis(host="localhost",port="http://localhost:6379")
queue = Queue(connection=redis_conn)
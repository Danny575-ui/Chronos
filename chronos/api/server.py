from fastapi import FastAPI
from pydantic import BaseModel
app = FastAPI(title='Chronos API')
class QueryRequest(BaseModel):
    q: str
@app.get('/ping')
def ping():
    return {'status': 'ok'}
@app.post('/query')
def query(req: QueryRequest):
    return {'answer': 'Placeholder. Integrate with Chronos pipeline.'}

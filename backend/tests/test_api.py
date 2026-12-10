from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)
def test_health_and_run_are_available():
 assert client.get('/health').status_code==200
 run=client.post('/api/evaluations/run',json={'strategy':'baseline','candidate_id':'c1','top_k':5})
 assert run.status_code==200 and run.json()['metrics']['recommendations']==5
def test_api_validation():
 assert client.post('/api/evaluations/run',json={'strategy':'bad'}).status_code==422

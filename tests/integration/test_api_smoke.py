from fastapi.testclient import TestClient
from backend.api.main import app

def test_openapi_exposes_explain_and_hitl():
    with TestClient(app) as client:
        schema=client.get('/openapi.json').json()
        assert '/explain' in schema['paths']
        assert '/hitl/pending' in schema['paths']
        assert client.get('/healthz').json()=={'status':'ok'}

def test_public_terms():
    with TestClient(app) as client:
        assert client.get('/terms').status_code==200

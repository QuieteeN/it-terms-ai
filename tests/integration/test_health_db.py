from fastapi.testclient import TestClient
from backend.api.main import app

def test_health_database():
    with TestClient(app) as client:
        assert client.get('/health').json() == {'status':'ok','database':'healthy'}

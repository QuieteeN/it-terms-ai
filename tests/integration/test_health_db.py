from fastapi.testclient import TestClient
from backend.api.main import app

def test_health_database():
    with TestClient(app) as client:
        response=client.get('/health')
        assert response.status_code==200
        assert response.json()['services']['database']['healthy'] is True

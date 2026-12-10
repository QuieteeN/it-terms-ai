from backend.worker.tasks import enqueue_reindex

def test_worker_disabled_by_default(monkeypatch):
    monkeypatch.setenv('ENABLE_WORKER','false')
    assert enqueue_reindex('docker') is False

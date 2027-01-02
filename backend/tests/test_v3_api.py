from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.api.routes import science_v3 as v3

app = FastAPI()
app.include_router(v3.router)
client = TestClient(app)


def test_catalog_and_sites():
    rows = client.get('/science/v3/catalog').json()['earth']
    assert len(rows) == 168
    for target in ('jezero', 'hadley'):
        for key in ('earth_+15_-090', 'earth_+60_+170'):
            result = client.get('/science/v3/site', params=dict(target=target, earth_id=key))
            assert result.json()['summary'] == rows[key]
    assert client.get('/science/v3/site?target=jezero&earth_id=missing').status_code == 404
    assert client.get('/science/v3/site?target=venus&earth_id=x').status_code == 422


def test_missing_snapshot():
    from tempfile import TemporaryDirectory
    from pathlib import Path
    from unittest.mock import patch

    v3.snapshot.cache_clear()
    with TemporaryDirectory() as folder, patch.object(v3, 'ROOT', Path(folder)):
        assert client.get('/science/v3/catalog').status_code == 503

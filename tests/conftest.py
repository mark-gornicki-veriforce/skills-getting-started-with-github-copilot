import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def activities(monkeypatch):
    data = {
        "Chess Club": {
            "description": "Play chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["alice+chess@example.com", "bob@example.com"],
        },
        "Other Club": {
            "description": "Meet friends",
            "schedule": "Mondays",
            "max_participants": 10,
            "participants": ["alice+chess@example.com"],
        },
    }
    monkeypatch.setattr(app_module, "activities", data)
    return data


@pytest.fixture
def client(activities):
    with TestClient(app_module.app) as test_client:
        yield test_client

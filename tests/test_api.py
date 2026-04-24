from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_and_get_task_front_back_split() -> None:
    payload = {
        "mode": "auto",
        "count": 1,
        "front_asset_url": "https://example.com/front.png",
        "back_asset_url": "https://example.com/back.png",
    }
    create_response = client.post("/tasks", json=payload)
    assert create_response.status_code == 200

    data = create_response.json()
    assert data["mode"] == "front_back_split"
    assert data["trace_id"].startswith("trace_")
    assert data["provider_requested"] == "mock"
    assert data["provider_used"] == "mock"
    assert data["fallback_used"] is False
    assert data["expected_count"] == 2
    assert len(data["steps"]) == 2
    assert [s["step_name"] for s in data["steps"]] == ["front", "back"]

    task_id = data["task_id"]
    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 200
    get_data = get_response.json()
    assert get_data["task_id"] == task_id
    assert get_data["expected_count"] == 2


def test_auto_mode_model_bg_single_step() -> None:
    payload = {
        "mode": "auto",
        "count": 2,
        "model_asset_url": "https://example.com/model.png",
        "background_asset_url": "https://example.com/bg.png",
    }
    response = client.post("/tasks", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "model_bg_single_step"
    assert body["expected_count"] == 2
    assert len(body["steps"]) == 1
    assert body["steps"][0]["step_name"] == "model_bg_single_step"


def test_forced_mode_validation_error() -> None:
    payload = {
        "mode": "front_back_split",
        "count": 1,
        "front_asset_url": "https://example.com/front.png",
    }
    response = client.post("/tasks", json=payload)
    assert response.status_code == 400
    body = response.json()
    assert "requires both front_asset_url and back_asset_url" in body["detail"]
    assert body["failure_tag"] == "input_invalid"
    assert body["code"] == "INPUT_INVALID"


def test_invalid_fail_steps_returns_input_invalid_tag() -> None:
    payload = {
        "mode": "auto",
        "count": 1,
        "simulate": {"fail_steps": ["not_existing_step"]},
    }
    response = client.post("/tasks", json=payload)
    assert response.status_code == 400
    body = response.json()
    assert "simulate.fail_steps contains unknown step names" in body["detail"]
    assert body["failure_tag"] == "input_invalid"
    assert body["code"] == "INPUT_INVALID"


def test_not_found_task() -> None:
    response = client.get("/tasks/task_not_exist")
    assert response.status_code == 404


def test_provider_openai_fallback_to_mock_when_enabled(monkeypatch) -> None:
    monkeypatch.setenv("AIGC_FALLBACK_TO_MOCK", "1")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    payload = {"mode": "auto", "provider": "openai_compatible", "count": 1}

    response = client.post("/tasks", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "completed"
    assert body["provider_requested"] == "openai_compatible"
    assert body["provider_used"] == "mock"
    assert body["fallback_used"] is True
    assert any(error.get("failure_tag") == "provider_fallback" for error in body["errors"])


def test_provider_openai_failed_when_fallback_disabled(monkeypatch) -> None:
    monkeypatch.setenv("AIGC_FALLBACK_TO_MOCK", "0")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    payload = {"mode": "auto", "provider": "openai_compatible", "count": 1}

    response = client.post("/tasks", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "failed"
    assert body["provider_requested"] == "openai_compatible"
    assert body["provider_used"] == "openai_compatible"
    assert body["fallback_used"] is False
    assert any(error.get("failure_tag") == "provider_api_error" for error in body["errors"])


def test_provider_real_alias_normalized_to_openai_compatible(monkeypatch) -> None:
    monkeypatch.setenv("AIGC_FALLBACK_TO_MOCK", "1")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    payload = {"mode": "auto", "provider": "real", "count": 1}

    response = client.post("/tasks", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["provider_requested"] == "openai_compatible"
    assert body["provider_used"] == "mock"
    assert body["fallback_used"] is True
    assert any(error.get("failure_tag") == "provider_fallback" for error in body["errors"])

import json

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def parse_events(text: str) -> list:

    events = []

    for block in text.split("\n\n"):

        if not block.startswith("data: "):

            continue

        data = block[6:]

        if data == "[DONE]":

            events.append("[DONE]")

        else:

            events.append(
                json.loads(data)
            )

    return events


def request_stream(
    message: str,
    **kwargs,
):

    payload = {
        "message": message,
        "mode": "offline",
        "delay_ms": 0,
    }

    payload.update(kwargs)

    return client.post(
        "/api/chat",
        json=payload,
    )


def test_health():

    response = client.get(
        "/api/health"
    )

    assert response.status_code == 200

    assert (
        response.json()["status"]
        == "ok"
    )


def test_homepage():

    response = client.get("/")

    assert response.status_code == 200

    assert (
        "FastAPI Streaming Agent"
        in response.text
    )


def test_text_stream():

    response = request_stream(
        "Explain FastAPI streaming."
    )

    assert response.status_code == 200

    assert (
        "text/event-stream"
        in response.headers["content-type"]
    )

    events = parse_events(
        response.text
    )

    assert events[0]["type"] == "start"

    assert events[-1] == "[DONE]"

    content = "".join(

        event["content"]

        for event in events

        if isinstance(event, dict)

        and event.get("type") == "delta"

    )

    assert (
        "Explain FastAPI streaming."
        in content
    )

    assert len(content) > 0


def test_markdown_preview_stream():
    response = request_stream(
        "请使用 Markdown 标题、表格和 Python 代码块介绍 FastAPI StreamingResponse。"
    )
    assert response.status_code == 200

    events = parse_events(response.text)
    content = "".join(
        event["content"]
        for event in events
        if isinstance(event, dict) and event.get("type") == "delta"
    )

    assert "\n\n## FastAPI StreamingResponse\n\n" in content
    assert "| 组件 | 作用 |\n| --- | --- |\n" in content
    assert "\n\n```python\nimport asyncio\n" in content
    assert content.endswith("\n```\n")
    assert events[-1] == "[DONE]"


def test_tool_stream():

    response = request_stream(
        "Create an image design brief."
    )

    events = parse_events(
        response.text
    )

    tool_calls = [

        event

        for event in events

        if isinstance(event, dict)

        and event.get("type") == "tool_call"

    ]

    tool_results = [

        event

        for event in events

        if isinstance(event, dict)

        and event.get("type") == "tool_result"

    ]

    assert len(tool_calls) == 1

    assert len(tool_results) == 1

    assert (
        tool_calls[0]["name"]
        == "create_image_brief"
    )

    assert (
        tool_calls[0]["id"]
        == tool_results[0]["tool_call_id"]
    )

    result = json.loads(
        tool_results[0]["content"]
    )

    assert result["status"] == "success"

    assert events[-1] == "[DONE]"


def test_unicode_stream():

    response = request_stream(
        "你好，FastAPI！"
    )

    events = parse_events(
        response.text
    )

    content = "".join(

        event["content"]

        for event in events

        if isinstance(event, dict)

        and event.get("type") == "delta"

    )

    assert "你好，FastAPI！" in content


def test_invalid_message():

    response = request_stream(
        "   "
    )

    assert response.status_code == 422


def test_invalid_delay():

    response = request_stream(
        "Hello",
        delay_ms=-1,
    )

    assert response.status_code == 422


def test_invalid_mode():

    response = request_stream(
        "Hello",
        mode="invalid",
    )

    assert response.status_code == 422


def test_live_missing_api_key(
    monkeypatch,
):

    monkeypatch.setenv(
        "LLM_PROVIDER",
        "volcano",
    )

    monkeypatch.setenv(
        "VOLCANO_API_KEY",
        "",
    )

    response = request_stream(
        "Hello",
        mode="live",
    )

    events = parse_events(
        response.text
    )

    assert response.status_code == 200

    assert any(

        isinstance(event, dict)

        and event.get("type") == "error"

        for event in events

    )

    assert events[-1] == "[DONE]"

import asyncio
import json
import socket
from concurrent.futures import Future
from threading import Event, Thread

import httpx
import pytest
import uvicorn
from langchain_core.messages import AIMessageChunk

from app.main import app
from app.services.offline_agent import OfflineAgent


TIMEOUT = 5
PAYLOAD = {"message": "Stream two chunks", "mode": "offline", "delay_ms": 0}


@pytest.fixture
def gated_stream(monkeypatch):
    started = Event()
    paused = Event()
    closed = Event()
    advance = Future()

    async def gated_astream(self, *args, **kwargs):
        try:
            yield "messages", (AIMessageChunk(content="first"), {})
            paused.set()
            await asyncio.shield(asyncio.wrap_future(advance))
            yield "messages", (AIMessageChunk(content="second"), {})
        finally:
            closed.set()

    monkeypatch.setattr(OfflineAgent, "astream", gated_astream)

    class TestServer(uvicorn.Server):
        async def startup(self, sockets=None):
            await super().startup(sockets=sockets)
            started.set()

    server = TestServer(uvicorn.Config(
        app,
        log_config=None,
        access_log=False,
        timeout_graceful_shutdown=1,
    ))

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        host, port = listener.getsockname()
        thread = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()
        try:
            assert started.wait(TIMEOUT) and server.started, "Uvicorn failed to start"
            with httpx.Client(
                base_url=f"http://{host}:{port}", timeout=TIMEOUT, trust_env=False
            ) as client:
                yield client, advance, paused, closed
        finally:
            if not advance.done():
                advance.set_result(None)
            server.should_exit = True
            thread.join(TIMEOUT)
            assert not thread.is_alive(), "Uvicorn failed to stop"


def sse_events(response):
    response.raise_for_status()
    assert response.headers["content-type"].startswith("text/event-stream")
    lines = response.iter_lines()
    for line in lines:
        assert line.startswith("data: ")
        assert next(lines) == ""
        data = line[6:]
        yield data if data == "[DONE]" else json.loads(data)


def test_sse_delivers_data_before_producer_finishes(gated_stream):
    client, advance, paused, closed = gated_stream
    with client.stream("POST", "/api/chat", json=PAYLOAD) as response:
        events = sse_events(response)
        assert next(events)["type"] == "start"
        assert next(events) == {"type": "delta", "content": "first"}
        assert paused.wait(TIMEOUT)
        assert not closed.is_set()

        advance.set_result(None)
        assert list(events) == [{"type": "delta", "content": "second"}, "[DONE]"]
        assert closed.is_set()


def test_client_disconnect_closes_paused_producer(gated_stream):
    client, advance, paused, closed = gated_stream
    with client.stream("POST", "/api/chat", json=PAYLOAD) as response:
        events = sse_events(response)
        assert next(events)["type"] == "start"
        assert next(events) == {"type": "delta", "content": "first"}
        assert paused.wait(TIMEOUT)
        assert not closed.is_set()

    assert closed.wait(TIMEOUT), "Producer remained open after the response was closed"
    assert not advance.done()

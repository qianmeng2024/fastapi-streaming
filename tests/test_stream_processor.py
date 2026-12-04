import asyncio
import json

from langchain_core.messages import (
    AIMessageChunk,
    ToolMessage,
)

from app.services.stream_processor import (
    StreamProcessor,
    format_sse,
)


def decode_event(event):

    return json.loads(
        event.removeprefix("data: ").strip()
    )


async def collect_events(generator):

    return [

        event

        async for event in generator

    ]


def test_sse_format():

    event = format_sse({
        "type": "delta",
        "content": "你好",
    })

    assert event.startswith(
        "data: "
    )

    assert event.endswith(
        "\n\n"
    )

    data = decode_event(event)

    assert data["content"] == "你好"


def test_text_chunk():

    processor = StreamProcessor()

    chunk = AIMessageChunk(
        id="message-1",
        content="Hello",
    )

    events = asyncio.run(

        collect_events(
            processor.handle_message(
                chunk
            )
        )

    )

    assert len(events) == 1

    event = decode_event(
        events[0]
    )

    assert event["type"] == "delta"

    assert event["content"] == "Hello"


def test_tool_argument_fragments():

    processor = StreamProcessor()

    first = processor.handle_tool_call_chunk(
        "message-1",
        {
            "id": "call-1",
            "name": "create_image_brief",
            "index": 0,
            "args": '{"prompt":',
        },
    )

    assert first is None

    second = processor.handle_tool_call_chunk(
        "message-1",
        {
            "id": None,
            "name": None,
            "index": 0,
            "args": '"A poster"}',
        },
    )

    assert second is not None

    event = decode_event(second)

    assert event["id"] == "call-1"

    assert (
        event["arguments"]["prompt"]
        == "A poster"
    )

    assert (
        event["name"]
        == "create_image_brief"
    )


def test_multiple_tool_call_isolation():

    processor = StreamProcessor()

    processor.handle_tool_call_chunk(
        "message-1",
        {
            "id": "call-a",
            "name": "tool_a",
            "index": 0,
            "args": '{"value":',
        },
    )

    processor.handle_tool_call_chunk(
        "message-1",
        {
            "id": "call-b",
            "name": "tool_b",
            "index": 1,
            "args": '{"value":',
        },
    )

    event_a = (
        processor.handle_tool_call_chunk(
            "message-1",
            {
                "id": None,
                "name": None,
                "index": 0,
                "args": "10}",
            },
        )
    )

    event_b = (
        processor.handle_tool_call_chunk(
            "message-1",
            {
                "id": None,
                "name": None,
                "index": 1,
                "args": "20}",
            },
        )
    )

    data_a = decode_event(event_a)

    data_b = decode_event(event_b)

    assert data_a["id"] == "call-a"

    assert data_b["id"] == "call-b"

    assert (
        data_a["arguments"]["value"]
        == 10
    )

    assert (
        data_b["arguments"]["value"]
        == 20
    )


def test_tool_result():

    processor = StreamProcessor()

    message = ToolMessage(
        content='{"status":"success"}',
        tool_call_id="call-1",
    )

    events = asyncio.run(

        collect_events(
            processor.handle_message(
                message
            )
        )

    )

    assert len(events) == 1

    event = decode_event(events[0])

    assert event["type"] == "tool_result"

    assert (
        event["tool_call_id"]
        == "call-1"
    )

    assert (
        json.loads(
            event["content"]
        )["status"]
        == "success"
    )
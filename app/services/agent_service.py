import asyncio
import logging
import uuid

from contextlib import aclosing

from typing import AsyncGenerator

from langgraph.prebuilt import (
    create_react_agent,
)

from app.llm.factory import create_llm

from app.services.offline_agent import (
    OfflineAgent,
)

from app.services.stream_processor import (
    StreamProcessor,
    format_sse,
)

from app.tools.local_tools import TOOLS


logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """
You are a streaming AI assistant.

Your responsibilities:

1. Answer user questions clearly and concisely.
2. Use create_image_brief when the user requests
   an image design plan or marketing poster brief.
3. Use get_project_info when the user asks about
   this project's technical implementation.
4. Explain tool results after execution.
5. Never claim to have generated an actual image.
6. Respond in the same language as the user.
"""


def create_agent():

    model = create_llm()

    agent = create_react_agent(
        name="streaming_agent",
        model=model,
        tools=TOOLS,
        prompt=SYSTEM_PROMPT,
    )

    logger.info(
        "LangGraph Agent created"
    )

    return agent


async def process_chat_stream(
    messages: list[dict],
    session_id: str | None = None,
    mode: str = "offline",
    delay_ms: int = 40,
) -> AsyncGenerator[str, None]:

    session_id = (
        session_id
        or str(uuid.uuid4())
    )

    logger.info(
        "Streaming started: session=%s, mode=%s",
        session_id,
        mode,
    )

    try:

        yield format_sse({
            "type": "start",
            "session_id": session_id,
            "mode": mode,
        })

        if mode == "offline":

            agent = OfflineAgent(
                delay_ms=delay_ms,
            )

        elif mode == "live":

            agent = create_agent()

        else:

            raise ValueError(
                "Unsupported agent mode"
            )

        processor = StreamProcessor(
            session_id=session_id,
        )

        stream = processor.process_stream(
            agent,
            messages,
        )

        async with aclosing(stream):

            async for event in stream:

                yield event

    except asyncio.CancelledError:

        logger.info(
            "Client disconnected: session=%s",
            session_id,
        )

        raise

    except Exception:

        logger.exception(
            "Streaming failed: session=%s",
            session_id,
        )

        # Do not expose API keys, upstream
        # responses, or stack traces to clients.
        yield format_sse({
            "type": "error",
            "error": (
                "Agent streaming failed. "
                "Check server configuration and logs."
            ),
        })

        yield "data: [DONE]\n\n"

    finally:

        logger.info(
            "Streaming closed: session=%s",
            session_id,
        )
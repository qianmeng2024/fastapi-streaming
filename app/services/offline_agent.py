import asyncio
import json
import uuid

from typing import AsyncGenerator

from langchain_core.messages import (
    AIMessageChunk,
    ToolMessage,
)

from app.tools.local_tools import (
    create_image_brief,
)


class OfflineAgent:

    def __init__(
        self,
        delay_ms: int = 40,
    ):

        self.delay = delay_ms / 1000

    async def pause(self):

        await asyncio.sleep(
            self.delay
        )

    async def astream(
        self,
        inputs: dict,
        config: dict | None = None,
        stream_mode=None,
    ) -> AsyncGenerator:

        messages = inputs.get(
            "messages",
            [],
        )

        user_message = (
            messages[-1].content
            if messages
            else ""
        )

        user_message = str(
            user_message
        )

        message_id = (
            f"offline-{uuid.uuid4().hex}"
        )

        metadata = {
            "langgraph_node": "agent",
        }

        intro = (
            f"Your request: {user_message}\n\n"
            "This is an offline example "
            "using the same SSE processor as the live Agent.\n\n"
        )

        # Emit incremental AI message chunks.
        for char in intro:

            await self.pause()

            yield (
                "messages",
                (
                    AIMessageChunk(
                        id=message_id,
                        content=char,
                    ),
                    metadata,
                ),
            )

        keywords = [
            "image",
            "poster",
            "tool",
            "图片",
            "海报",
            "工具",
        ]

        use_tool = any(
            keyword in user_message.lower()
            for keyword in keywords
        )

        if use_tool:

            tool_call_id = (
                f"call_{uuid.uuid4().hex}"
            )

            arguments = {
                "prompt": user_message,
                "style": "minimalist",
            }

            arguments_json = json.dumps(
                arguments,
                ensure_ascii=False,
            )

            # Simulate fragmented tool arguments.
            # The first chunk carries the ID and name.
            # Later chunks carry only the arguments.
            fragments = [

                arguments_json[i:i + 8]

                for i in range(
                    0,
                    len(arguments_json),
                    8,
                )

            ]

            for index, fragment in enumerate(
                fragments
            ):

                await self.pause()

                tool_chunk = {
                    "name": (
                        "create_image_brief"
                        if index == 0
                        else None
                    ),
                    "id": (
                        tool_call_id
                        if index == 0
                        else None
                    ),
                    "args": fragment,
                    "index": 0,
                    "type": "tool_call_chunk",
                }

                yield (
                    "messages",
                    (
                        AIMessageChunk(
                            id=message_id,
                            content="",
                            tool_call_chunks=[
                                tool_chunk
                            ],
                        ),
                        metadata,
                    ),
                )

            # Execute the local tool.
            result = await create_image_brief.ainvoke(
                arguments
            )

            yield (
                "messages",
                (
                    ToolMessage(
                        content=result,
                        tool_call_id=tool_call_id,
                        name="create_image_brief",
                    ),
                    {
                        "langgraph_node": "tools",
                    },
                ),
            )

            conclusion = (
                "\n\nThe image design brief "
                "has been prepared successfully."
            )

        elif "markdown" in user_message.lower():

            conclusion = (
                "## FastAPI StreamingResponse\n\n"
                "| 组件 | 作用 |\n"
                "| --- | --- |\n"
                "| 异步生成器 | 逐段生成数据 |\n"
                "| `StreamingResponse` | 将每一段数据发送给客户端 |\n\n"
                "```python\n"
                "import asyncio\n\n"
                "from fastapi import FastAPI\n"
                "from fastapi.responses import StreamingResponse\n\n"
                "app = FastAPI()\n\n\n"
                "async def chunks():\n"
                "    yield 'first\\n'\n"
                "    await asyncio.sleep(0.5)\n"
                "    yield 'second\\n'\n\n\n"
                "@app.get('/stream')\n"
                "async def stream():\n"
                "    return StreamingResponse(chunks(), media_type='text/plain')\n"
                "```\n"
            )

        else:

            conclusion = (
                "FastAPI sends each message chunk "
                "as soon as it becomes available. "
                "The frontend displays the response "
                "without waiting for the entire output."
            )

        final_message_id = (
            f"offline-{uuid.uuid4().hex}"
        )

        for char in conclusion:

            await self.pause()

            yield (
                "messages",
                (
                    AIMessageChunk(
                        id=final_message_id,
                        content=char,
                    ),
                    metadata,
                ),
            )

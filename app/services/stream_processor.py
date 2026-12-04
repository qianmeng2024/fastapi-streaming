import json
import logging

from contextlib import aclosing

from typing import (
    Any,
    AsyncGenerator,
)

from langchain_core.messages import (
    AIMessage,
    AIMessageChunk,
    HumanMessage,
    ToolMessage,
)

from app.config import RECURSION_LIMIT


logger = logging.getLogger(__name__)


def format_sse(
    event: dict,
) -> str:

    return (
        "data: "
        + json.dumps(
            event,
            ensure_ascii=False,
            default=str,
        )
        + "\n\n"
    )


class StreamProcessor:

    def __init__(
        self,
        session_id: str | None = None,
    ):

        self.session_id = session_id

        self.recursion_limit = (
            RECURSION_LIMIT
        )

        self.tool_call_names: dict[
            str, str
        ] = {}

        self.tool_call_args_buffer: dict[
            str, str
        ] = {}

        self.tool_call_args: dict[
            str, dict
        ] = {}

        self.tool_call_slots: dict[
            tuple, str
        ] = {}

        self.emitted_tool_calls: dict[
            str, str
        ] = {}

        self.streamed_message_ids: set[
            str
        ] = set()

    @staticmethod
    def convert_messages(
        messages: list[dict],
    ) -> list:

        result = []

        for message in messages:

            role = message.get("role")

            content = message.get(
                "content",
                "",
            )

            if role == "user":

                result.append(
                    HumanMessage(
                        content=content,
                    )
                )

            elif role == "assistant":

                result.append(
                    AIMessage(
                        content=content,
                    )
                )

        return result

    @staticmethod
    def extract_text(
        content: Any,
    ) -> str:

        if isinstance(content, str):

            return content

        if isinstance(content, list):

            texts = []

            for block in content:

                if isinstance(block, str):

                    texts.append(block)

                elif isinstance(block, dict):

                    if block.get("type") == "text":

                        texts.append(
                            block.get(
                                "text",
                                "",
                            )
                        )

            return "".join(texts)

        return ""

    def build_tool_event(
        self,
        tool_call_id: str,
        name: str,
        arguments: dict,
    ) -> str | None:

        signature = json.dumps(
            {
                "name": name,
                "arguments": arguments,
            },
            sort_keys=True,
            ensure_ascii=False,
            default=str,
        )

        if (
            self.emitted_tool_calls.get(
                tool_call_id
            ) == signature
        ):

            return None

        self.emitted_tool_calls[
            tool_call_id
        ] = signature

        return format_sse({
            "type": "tool_call",
            "id": tool_call_id,
            "name": name,
            "arguments": arguments,
        })

    def handle_tool_call_chunk(
        self,
        message_id: str | None,
        chunk: dict,
    ) -> str | None:

        index = chunk.get("index")

        if index is None:
            index = 0

        slot = (
            message_id or "__current__",
            index,
        )

        tool_call_id = chunk.get("id")

        name = chunk.get("name")

        args_chunk = chunk.get("args")

        if tool_call_id:

            self.tool_call_slots[
                slot
            ] = tool_call_id

        else:

            tool_call_id = (
                self.tool_call_slots.get(slot)
            )

        if not tool_call_id:

            return None

        if name:

            self.tool_call_names[
                tool_call_id
            ] = name

        name = self.tool_call_names.get(
            tool_call_id
        )

        if isinstance(args_chunk, str):

            self.tool_call_args_buffer[
                tool_call_id
            ] = (
                self.tool_call_args_buffer.get(
                    tool_call_id,
                    "",
                )
                + args_chunk
            )

            try:

                arguments = json.loads(
                    self.tool_call_args_buffer[
                        tool_call_id
                    ]
                )

            except json.JSONDecodeError:

                # JSON is incomplete.
                # Wait for subsequent chunks.
                return None

        elif isinstance(args_chunk, dict):

            arguments = dict(args_chunk)

        else:

            return None

        if not isinstance(arguments, dict):

            return None

        self.tool_call_args[
            tool_call_id
        ] = arguments

        if not name:

            return None

        return self.build_tool_event(
            tool_call_id,
            name,
            arguments,
        )

    def handle_complete_tool_call(
        self,
        tool_call: dict,
    ) -> str | None:

        tool_call_id = tool_call.get("id")

        name = tool_call.get("name")

        arguments = tool_call.get(
            "args",
            {},
        )

        if not tool_call_id or not name:

            return None

        if isinstance(arguments, str):

            try:

                arguments = json.loads(
                    arguments
                )

            except json.JSONDecodeError:

                return None

        if not isinstance(arguments, dict):

            return None

        self.tool_call_names[
            tool_call_id
        ] = name

        self.tool_call_args[
            tool_call_id
        ] = arguments

        return self.build_tool_event(
            tool_call_id,
            name,
            arguments,
        )

    def clear_tool_state(
        self,
        tool_call_id: str,
    ):

        self.tool_call_names.pop(
            tool_call_id,
            None,
        )

        self.tool_call_args.pop(
            tool_call_id,
            None,
        )

        self.tool_call_args_buffer.pop(
            tool_call_id,
            None,
        )

        self.emitted_tool_calls.pop(
            tool_call_id,
            None,
        )

        self.tool_call_slots = {

            slot: value

            for slot, value
            in self.tool_call_slots.items()

            if value != tool_call_id

        }

    async def handle_message(
        self,
        message: Any,
    ) -> AsyncGenerator[str, None]:

        if isinstance(message, ToolMessage):

            yield format_sse({
                "type": "tool_result",
                "tool_call_id": (
                    message.tool_call_id
                ),
                "content": message.content,
                "status": getattr(
                    message,
                    "status",
                    "success",
                ),
            })

            self.clear_tool_state(
                message.tool_call_id
            )

            return

        if isinstance(message, AIMessageChunk):

            text = self.extract_text(
                message.content
            )

            if text:

                if message.id:

                    self.streamed_message_ids.add(
                        message.id
                    )

                yield format_sse({
                    "type": "delta",
                    "content": text,
                })

            tool_chunks = (
                message.tool_call_chunks
                or []
            )

            if tool_chunks:

                for chunk in tool_chunks:

                    event = (
                        self.handle_tool_call_chunk(
                            message.id,
                            chunk,
                        )
                    )

                    if event is not None:

                        yield event

            else:

                for tool_call in (
                    message.tool_calls or []
                ):

                    event = (
                        self.handle_complete_tool_call(
                            tool_call
                        )
                    )

                    if event is not None:

                        yield event

            return

        # Compatibility with providers that emit
        # complete AIMessage objects.
        if isinstance(message, AIMessage):

            if (
                not message.id
                or message.id
                not in self.streamed_message_ids
            ):

                text = self.extract_text(
                    message.content
                )

                if text:

                    yield format_sse({
                        "type": "delta",
                        "content": text,
                    })

            for tool_call in (
                message.tool_calls or []
            ):

                event = (
                    self.handle_complete_tool_call(
                        tool_call
                    )
                )

                if event is not None:

                    yield event

    async def handle_chunk(
        self,
        chunk: Any,
    ) -> AsyncGenerator[str, None]:

        # LangGraph stream_mode=["messages"]
        # normally returns:
        #
        # ("messages", (message_chunk, metadata))

        if (
            isinstance(chunk, tuple)
            and len(chunk) == 2
            and isinstance(chunk[0], str)
        ):

            stream_type, chunk = chunk

            if stream_type != "messages":

                return

        # The message payload contains the
        # LangChain message and node metadata.
        if (
            isinstance(chunk, tuple)
            and len(chunk) == 2
            and isinstance(chunk[1], dict)
        ):

            message, metadata = chunk

        else:

            message = chunk

        async for event in self.handle_message(
            message
        ):

            yield event

    async def process_stream(
        self,
        agent: Any,
        messages: list[dict],
    ) -> AsyncGenerator[str, None]:

        langchain_messages = (
            self.convert_messages(messages)
        )

        chunk_count = 0

        source = agent.astream(
            {
                "messages": langchain_messages,
            },
            {
                "recursion_limit": (
                    self.recursion_limit
                ),
            },
            stream_mode=["messages"],
        )

        async with aclosing(source):

            async for chunk in source:

                chunk_count += 1

                async for event in (
                    self.handle_chunk(chunk)
                ):

                    # Immediately emit each SSE event.
                    yield event

        logger.info(
            "Stream completed: session=%s, chunks=%d",
            self.session_id,
            chunk_count,
        )

        yield "data: [DONE]\n\n"
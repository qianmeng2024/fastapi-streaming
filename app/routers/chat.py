from fastapi import APIRouter

from fastapi.responses import (
    StreamingResponse,
)

from app.schemas import ChatRequest

from app.services.agent_service import (
    process_chat_stream,
)


router = APIRouter()


@router.post(
    "/chat",
    response_class=StreamingResponse,
    responses={
        200: {
            "content": {
                "text/event-stream": {}
            },
            "description": (
                "Server-Sent Events stream"
            ),
        }
    },
)
async def chat(
    request: ChatRequest,
):

    messages = [

        message.model_dump()

        for message in request.messages

    ]

    messages.append({
        "role": "user",
        "content": request.message,
    })

    return StreamingResponse(

        process_chat_stream(
            messages=messages,
            session_id=request.session_id,
            mode=request.mode,
            delay_ms=request.delay_ms,
        ),

        media_type="text/event-stream",

        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
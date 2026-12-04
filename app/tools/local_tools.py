import json

from langchain_core.tools import tool


@tool
def create_image_brief(
    prompt: str,
    style: str = "minimalist",
) -> str:
    """
    Create a structured image design brief from
    the user's prompt and preferred visual style.
    This tool returns a design plan, not a generated image.
    """

    result = {
        "status": "success",
        "type": "image_brief",
        "prompt": prompt,
        "style": style,
        "aspect_ratio": "16:9",
        "elements": [
            "Main product",
            "Clean background",
            "Readable headline",
        ],
        "description": (
            f"A {style} design based on: {prompt}"
        ),
    }

    return json.dumps(
        result,
        ensure_ascii=False,
    )


@tool
def get_project_info() -> str:
    """
    Return technical information about
    the FastAPI streaming project.
    """

    result = {
        "project": "FastAPI Streaming Agent",
        "framework": "FastAPI",
        "agent": "LangGraph",
        "protocol": "SSE",
        "streaming": True,
        "supported_events": [
            "start",
            "delta",
            "tool_call",
            "tool_result",
            "error",
        ],
    }

    return json.dumps(
        result,
        ensure_ascii=False,
    )


TOOLS = [
    create_image_brief,
    get_project_info,
]
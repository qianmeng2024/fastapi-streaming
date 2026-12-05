# FastAPI Streaming Agent

## Overview

An SSE example that streams text and tool events from `POST /api/chat`.
Offline mode uses local examples and runs without an API key.

## Installation

Use Python 3.12. Open a terminal in the extracted `fastapi-streaming` folder.

```powershell
python -m venv .venv
$streamingPython = '.\.venv\Scripts\python.exe'
& $streamingPython -m pip install -r requirements-lock.txt
```

On macOS or Linux, use `./.venv/bin/python` with the same `-m` commands.
If a Windows-pinned dependency is unavailable, install from `requirements.txt`.

## Usage

```powershell
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open [the streaming interface](http://127.0.0.1:8000/).
[Swagger UI](http://127.0.0.1:8000/docs) and [ReDoc](http://127.0.0.1:8000/redoc)
use local assets.

### Verify streaming

With the server running, send this request from another PowerShell terminal.

```powershell
'{"message":"Create an image brief for a sportswear poster.","mode":"offline","delay_ms":40}' | curl.exe -N -X POST "http://127.0.0.1:8000/api/chat" -H "Content-Type: application/json" --data-binary "@-"
```

Expect a `start` event, incremental `delta` events, a `tool_call` for
`create_image_brief`, its matching `tool_result`, and a final `data: [DONE]`.
This tool generates an image brief. In the browser, **Markdown Preview**
streams a sample heading, table, and Python code block.

### Live mode

If `.env` does not exist, copy `.env.example` to `.env`. Set a key and a model
that supports streaming and tool calls. Restart the server and select **Live**.

| Provider | Configuration |
| --- | --- |
| Volcano Engine | `LLM_PROVIDER=volcano`, `VOLCANO_API_KEY`, `VOLCANO_MODEL_NAME` |
| SiliconFlow | `LLM_PROVIDER=siliconflow`, `OPENAI_API_KEY`, `MODEL_NAME` |

Keep credentials in your local `.env`. Missing, blank, or invalid
`RECURSION_LIMIT` falls back to `25`. Invalid nonblank values log a warning.

## Contributing

Include a reproduction for changes to SSE events or cancellation. Before
submitting a pull request, run `python -m pytest -q` in the virtual environment.

## License

No repository-wide code license is declared. Bundled libraries retain their
upstream licenses. [Third-party licenses](static/vendor/licenses/)

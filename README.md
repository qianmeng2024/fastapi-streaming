# FastAPI Streaming Agent

## Overview

An SSE example that streams text and tool events from `POST /api/chat`.
Offline mode uses local examples and runs without an API key.

The sample has two parts. FastAPI validates requests and sends the response
as Server-Sent Events (SSE). The browser reads those events and updates the
conversation as text arrives. Live mode connects the same stream processor
to a configured chat model.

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

## Project layout

| Path | Purpose |
| --- | --- |
| `app/main.py` | FastAPI app, health route, local API documentation |
| `app/routers/chat.py` | `POST /api/chat` endpoint |
| `app/schemas.py` | Request validation and field limits |
| `app/services/agent_service.py` | Offline or live agent selection and stream lifecycle |
| `app/services/stream_processor.py` | Converts model updates into browser events |
| `app/llm/` | Volcano Engine and SiliconFlow provider setup |
| `app/tools/local_tools.py` | Local image brief and project information tools |
| `static/` | Browser interface and locally bundled documentation assets |
| `tests/` | API, configuration, SSE, and static documentation checks |

## API reference

### `GET /api/health`

Returns the service status, application version, and supported modes. This
route can confirm that the server is responding before you try a chat request.

### `POST /api/chat`

Send a JSON object. The `message` field is required. Previous messages are
optional and are sent as context for the current response.

| Field | Type | Default | Constraint |
| --- | --- | --- | --- |
| `message` | string | required | 1 to 4,000 characters after trimming |
| `messages` | array | `[]` | Up to 20 user or assistant messages |
| `session_id` | string or null | generated | Up to 100 characters |
| `mode` | `offline` or `live` | `offline` | Any other value is rejected |
| `delay_ms` | integer | `40` | 0 to 500 milliseconds per offline chunk |

The response uses the `text/event-stream` content type. Each event is a JSON
object preceded by `data:` and followed by a blank line. A stream ends with
`data: [DONE]`.

| Event type | Meaning |
| --- | --- |
| `start` | The stream started and includes its session ID and mode |
| `delta` | A text fragment to append to the current assistant message |
| `tool_call` | The agent is invoking a named tool |
| `tool_result` | The local tool returned a result |
| `error` | The stream failed and the client should show a generic error |

The event stream may contain multiple `delta` events. Join their `content`
values in order to display the complete assistant text. Tool events may appear
between text fragments.

## Troubleshooting

- Live mode fails: check the provider, credential, base URL, and model ID.
- Output does not stream in a terminal: use curl.exe with the -N option.
- The browser cannot connect: confirm Uvicorn is running at the displayed address.
- A request is rejected: check required fields, limits, and the selected mode.
- A stream ends with an error: use its session ID to find the server log entry.

Offline mode demonstrates event handling without a provider request.

## Contributing

Include a reproduction for changes to SSE events or cancellation. Before
submitting a pull request, run `python -m pytest -q` in the virtual environment.

## License

No repository-wide code license is declared. Bundled libraries retain their
upstream licenses. [Third-party licenses](static/vendor/licenses/)

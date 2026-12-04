# FastAPI Streaming Agent

A standalone example of asynchronous streaming APIs
using FastAPI, LangGraph, and Server-Sent Events (SSE).

This project is adapted from an existing multimodal Agent
application. It extracts the streaming API, Agent orchestration,
LLM provider factory, and incremental message processing
components into an independently runnable example.

The application supports both offline example and
real LLM inference, including incremental text generation,
tool calling, structured tool results, and real-time
Markdown rendering.

## Features

### Backend

- FastAPI REST API
- StreamingResponse-based HTTP streaming
- Server-Sent Events (SSE)
- Asynchronous generators
- LangGraph ReAct Agent orchestration
- Multiple LLM provider support
- LLM provider factory pattern
- Incremental text streaming
- Fragmented JSON tool argument reconstruction
- Tool call isolation and identifier tracking
- Structured tool result streaming
- Request parameter validation
- Streaming error handling
- Client disconnection handling
- Conversation history support
- Offline and live execution modes

### Frontend

- Responsive two-column workspace
- Real-time streaming response rendering
- Markdown headings, lists, tables, and blockquotes
- Code syntax highlighting
- HTML sanitization using DOMPurify
- Restricted HTML tags and link protocols
- Streaming cursor animation
- Request cancellation using AbortController
- One-click answer copying
- Automatic response scrolling
- Tool execution monitoring
- Raw SSE event visualization
- Real-time performance metrics
- Throttled Markdown rendering
- Bounded SSE event logs
- Locally hosted frontend dependencies

## Technology Stack

### Backend

| Technology | Version | Responsibility |
|---|---|---|
| Python | 3.12.8 | Backend programming |
| FastAPI | 0.165.0 | HTTP API framework |
| Uvicorn | 0.54.0 | ASGI server |
| Starlette | 1.10.0 | HTTP response infrastructure |
| LangGraph | 1.2.24 | Agent orchestration |
| LangGraph Prebuilt | 1.1.3 | ReAct Agent implementation |
| LangChain Core | 1.8.4 | Message and tool abstractions |
| LangChain OpenAI | 1.8.5 | LLM provider integration |
| OpenAI SDK | 3.59.0 | OpenAI-compatible API client |
| Pydantic | 2.14.4 | Request validation |
| Python-dotenv | 1.2.4 | Environment configuration |
| HTTPX | 0.28.1 | HTTP client and testing |
| pytest | 9.2.0 | Automated testing |

### Frontend

| Technology | Version | Responsibility |
|---|---|---|
| HTML5 | - | Page structure |
| CSS3 | - | Responsive interface |
| JavaScript | ES6+ | Streaming response processing |
| Marked.js | 18.3.0 | Markdown parsing |
| DOMPurify | 3.5.0 | HTML sanitization |
| Highlight.js | 11.12.0 | Code syntax highlighting |
| Fetch API | - | HTTP requests |
| ReadableStream | - | Incremental response consumption |
| TextDecoder | - | UTF-8 decoding |
| AbortController | - | Request cancellation |

## Project Structure

```text
fastapi-streaming/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── schemas.py
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── factory.py
│   │   ├── volcano.py
│   │   └── siliconflow.py
│   ├── routers/
│   │   ├── __init__.py
│   │   └── chat.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── agent_service.py
│   │   ├── offline_agent.py
│   │   └── stream_processor.py
│   └── tools/
│       ├── __init__.py
│       └── local_tools.py
├── static/
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   └── vendor/
│       ├── marked.umd.js
│       ├── purify.min.js
│       ├── highlight.min.js
│       ├── github-dark.min.css
│       └── licenses/
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   ├── test_http_stream.py
│   └── test_stream_processor.py
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-lock.txt
└── README.md
```

## System Architecture

```mermaid
flowchart TD
    A[Web Frontend] -->|POST /api/chat| B[FastAPI Router]
    B --> C[Agent Service]
    C --> D{Execution Mode}

    D -->|Offline| E[Offline Agent]
    D -->|Live| F[LangGraph ReAct Agent]

    F --> G[LLM Factory]
    G --> H[Volcano Engine]
    G --> I[SiliconFlow]

    E --> J[Local Tools]
    F --> J

    E --> K[Message Chunks]
    F --> K

    K --> L[Stream Processor]
    L --> M[SSE Serialization]
    M --> N[StreamingResponse]

    N -->|Incremental HTTP Response| O[ReadableStream]
    O --> P[UTF-8 Decoder and SSE Buffer]
    P --> Q[Event Dispatcher]

    Q --> R[Markdown Parser]
    R --> S[DOMPurify]
    S --> T[Response Rendering]

    Q --> U[Tool Execution Panel]
    Q --> V[SSE Event Monitor]
```

## Module Description

| Module | Responsibility |
|---|---|
| app/main.py | FastAPI initialization and static file serving |
| app/config.py | Environment variables and application configuration |
| app/schemas.py | Pydantic request models and validation |
| app/routers/chat.py | Streaming API endpoint |
| app/llm/base.py | Abstract LLM provider interface |
| app/llm/factory.py | LLM provider creation and selection |
| app/llm/volcano.py | Volcano Engine model integration |
| app/llm/siliconflow.py | SiliconFlow model integration |
| app/services/agent_service.py | Agent initialization and stream lifecycle management |
| app/services/offline_agent.py | Offline message chunk generation |
| app/services/stream_processor.py | Message processing and SSE serialization |
| app/tools/local_tools.py | Local example tools |
| static/app.js | SSE consumption and frontend rendering |
| static/style.css | Interface styling and responsive layout |
| static/index.html | Application interface |

## Installation

### Requirements

- Python 3.12 is recommended.
- A modern web browser is required.
- Offline mode runs without an API key.
- An API key and compatible model are required for Live mode.

The project was developed and tested on Windows using
Python 3.12.8.

### 1. Open the Project Folder

Clone the public repository and enter its folder.

```bash
git clone https://github.com/qianmeng2024/fastapi-streaming.git
cd fastapi-streaming
```

If you downloaded a ZIP, extract it and open the `fastapi-streaming` folder.

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

Install the tested dependency versions:

```bash
python -m pip install -r requirements-lock.txt
```

Alternatively, install the declared dependency ranges:

```bash
python -m pip install -r requirements.txt
```

The lock file records the Windows development environment.
Platform-specific dependencies may require adjustment when
running on Linux or macOS.

### 5. Verify Dependencies

```bash
python -m pip check
```

The frontend dependencies are included in static/vendor.
Node.js and npm are not required to run the application.

## Running the Application

Start the FastAPI server:

```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open the frontend:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/api/health

## Execution Modes

### Offline Mode

Offline mode is enabled by default.

It does not require an external API key or a model service.

The offline Agent produces deterministic AIMessageChunk
and ToolMessage objects, which are processed by the same
StreamProcessor used in Live mode.

Offline mode supports:

- Incremental text output
- Configurable generation delays
- Unicode text streaming
- Markdown preview with a table and a fenced Python code block
- Fragmented tool argument generation
- Local image brief tool execution
- Structured tool results
- Request cancellation

The generated text is simulated, but the HTTP streaming
connection and SSE event processing are real.

### Live Mode

Live mode uses a real LLM through a LangGraph ReAct Agent.

Supported provider adapters:

- Volcano Engine
- SiliconFlow

The configured model must support streaming responses
and tool calling.

### Volcano Engine Configuration

Copy the environment template:

```powershell
Copy-Item .env.example .env
```

The API key fields in `.env.example` are empty. Keep your credentials in
your local `.env` file, which Git ignores.

Configure the following variables:

```dotenv
LLM_PROVIDER=volcano

RECURSION_LIMIT=25

VOLCANO_API_KEY=YOUR_API_KEY

VOLCANO_BASE_URL=https://ark.cn-beijing.volces.com/api/v3

VOLCANO_MODEL_NAME=doubao-seed-2-1-pro-260915

VOLCANO_THINKING_ENABLED=false
```

The model above was successfully used during integration
testing. Model availability depends on account permissions,
provider configuration, and service availability.

The Base URL must not include /chat/completions or
/tokenization.

### SiliconFlow Configuration

```dotenv
LLM_PROVIDER=siliconflow

RECURSION_LIMIT=25

OPENAI_API_KEY=YOUR_API_KEY

OPENAI_BASE_URL=https://api.siliconflow.cn/v1

MODEL_NAME=YOUR_AVAILABLE_MODEL
```

The SiliconFlow adapter is implemented but was not included
in the recorded live integration tests.

Restart the backend after modifying environment variables.

Never commit API keys or the .env file.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Streaming example interface |
| GET | /api/health | Application health check |
| POST | /api/chat | Streaming Agent endpoint |
| GET | /docs | Swagger API documentation |
| GET | /redoc | ReDoc API documentation |

## Streaming API

### Request

```http
POST /api/chat
Content-Type: application/json
Accept: text/event-stream
```

Example request body:

```json
{
  "message": "Explain how FastAPI streaming works.",
  "messages": [],
  "session_id": null,
  "mode": "offline",
  "delay_ms": 40
}
```

### Request Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| message | string | Yes | Current user message |
| messages | array | No | Previous conversation messages |
| session_id | string | No | Session correlation identifier |
| mode | string | No | offline or live |
| delay_ms | integer | No | Offline generation delay in milliseconds |

The maximum user message length is 4,000 characters.

The client may provide up to 20 historical messages.

The delay_ms parameter accepts values from 0 to 500.

The delay setting only affects Offline mode.

## SSE Response Format

The server returns a streaming HTTP response with:

```http
Content-Type: text/event-stream
Cache-Control: no-cache
X-Accel-Buffering: no
```

Each application event is serialized as:

```text
data: {"type":"delta","content":"Hello"}

```

Every SSE event is terminated by two newline characters.

### Event Types

| Event | Description |
|---|---|
| start | Stream initialization and session information |
| delta | Incremental text content |
| tool_call | Tool name, identifier, and reconstructed arguments |
| tool_result | Tool execution result and status |
| error | Streaming failure information |
| [DONE] | End-of-stream marker |

### Example Event Sequence

```text
data: {"type":"start","session_id":"example","mode":"offline"}

data: {"type":"delta","content":"Hello"}

data: {"type":"delta","content":" World"}

data: {"type":"tool_call","id":"call_1","name":"get_project_info","arguments":{}}

data: {"type":"tool_result","tool_call_id":"call_1","content":"...","status":"success"}

data: [DONE]
```

The event sequence above is illustrative.

The frontend distinguishes successful completion from
streaming errors instead of treating every closed
connection as a successful response.

## Streaming Implementation

The FastAPI route returns a StreamingResponse backed
by an asynchronous generator.

```python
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
```

The StreamProcessor consumes Agent output incrementally.

```python
async for chunk in source:
    async for event in self.handle_chunk(chunk):
        yield event
```

In Live mode, the message source is obtained from
LangGraph agent.astream().

In Offline mode, the source is an offline asynchronous
message generator.

Both execution modes share the same SSE processing logic.

This allows the server to deliver available data without
waiting for the entire response to be generated.

Actual delivery timing may also depend on network conditions,
ASGI server behavior, and intermediary buffering.

## Incremental Tool Calling

Language model tool arguments may arrive across multiple
message chunks.

For example:

```text
Chunk 1: {"prompt":
Chunk 2: "A sportswear
Chunk 3: poster"}
```

The StreamProcessor:

1. Tracks tool call identifiers.
2. Associates chunks with message identifiers and tool indices.
3. Accumulates incomplete JSON argument fragments.
4. Parses the arguments when a complete JSON object is available.
5. Emits structured tool call events.
6. Associates tool results with their original call identifiers.
7. Clears temporary tool state after execution.

This avoids assuming that each incoming chunk contains
a complete JSON object.

## Local Tools

### create_image_brief

Creates a structured image design brief.

Example arguments:

```json
{
  "prompt": "A sportswear marketing poster",
  "style": "minimalist"
}
```

Example result:

```json
{
  "status": "success",
  "type": "image_brief",
  "prompt": "A sportswear marketing poster",
  "style": "minimalist",
  "aspect_ratio": "16:9",
  "elements": [
    "Main product",
    "Clean background",
    "Readable headline"
  ],
  "description": "A minimalist design based on: A sportswear marketing poster"
}
```

The tool generates a design plan rather than an actual image.

### get_project_info

Returns structured technical information about the
streaming example.

The tool can be selected by the real LangGraph Agent
when answering questions about the project.

## Frontend Streaming Pipeline

```mermaid
flowchart LR
    A[Fetch API] --> B[ReadableStream]
    B --> C[TextDecoder]
    C --> D[SSE Buffer]
    D --> E[Event Dispatcher]

    E --> F[Text Rendering]
    E --> G[Tool Cards]
    E --> H[Raw Event Log]

    F --> I[Marked.js]
    I --> J[DOMPurify]
    J --> K[Safe DOM Output]
    K --> L[Syntax Highlighting]
```

HTTP response chunks do not necessarily correspond
to complete SSE events.

The frontend maintains a persistent receive buffer
and processes events only after detecting a complete
SSE message boundary.

TextDecoder handles UTF-8 characters that may be split
across separate network chunks.

AbortController allows users to interrupt the request
while preserving previously received output.

## Markdown Rendering

The frontend supports:

- Multi-level headings
- Bold and italic text
- Ordered and unordered lists
- Markdown tables
- Blockquotes
- Inline code
- Fenced code blocks
- HTTP and HTTPS links
- Code syntax highlighting

Markdown rendering is throttled using an approximately
80 ms scheduling interval to reduce repeated DOM updates
during incremental generation.

Code syntax highlighting is applied during the final
rendering stage after streaming completes or is stopped.

If Markdown parsing or sanitization fails, the frontend
falls back to plain-text rendering.

## Frontend Security

Model-generated content is treated as untrusted input.

The frontend uses:

- DOMPurify HTML sanitization
- Explicit HTML tag and attribute allowlists
- Removal of unsafe HTML elements
- Removal of model-generated CSS classes
- HTTP and HTTPS link protocol restrictions
- Plain-text rendering for tool results and SSE logs

Script tags, embedded frames, images, forms, and other
unnecessary HTML elements are restricted.

Basic manual testing confirmed that the supplied script
and image payloads were not visibly rendered.

This example has not undergone a comprehensive
frontend security audit.

## Performance Monitoring

The interface displays four real-time metrics.

| Metric | Description |
|---|---|
| First Text | Time until the first non-empty text event is received |
| Elapsed Time | Total client-observed request duration |
| Characters | Number of received text characters |
| SSE Events | Number of processed application-level SSE events |

Character counts are not equivalent to model-specific
tokenizer counts.

SSE event counts are not equivalent to HTTP packet counts.

The raw event monitor retains the latest 2,000 events
to limit developer-console memory usage.

## Automated Testing

Run the complete test suite:

```bash
python -m pytest -v
```

### Test Coverage

The automated tests cover the following behavior.

- Health check endpoint
- Frontend page availability
- SSE text responses
- Markdown preview output in Offline mode
- Tool calling responses
- Unicode text processing
- Invalid message validation
- Invalid generation delay validation
- Invalid execution mode validation
- Missing API key handling
- SSE serialization
- Incremental message processing
- Fragmented tool argument reconstruction
- Multiple tool call isolation
- Tool result processing
- Delivery of an SSE event over a loopback HTTP connection while the stream is still open
- Cancellation of the stream producer after the HTTP client disconnects

To verify the installed dependencies, run `python -m pip check`.

For a browser check, open the frontend in Offline mode and select
**Markdown Preview**. Sending the prompt should render a heading,
a table, and a Python code block as the response streams in.

## Integration Test Results

The following measurements come from earlier local integration runs.

| Test Scenario | First Text | Elapsed Time | Characters | SSE Events |
|---|---:|---:|---:|---:|
| Offline text streaming | 0.05 s | 13.13 s | 283 | 285 |
| Offline tool calling | 0.05 s | 10.69 s | 217 | 221 |
| Offline Unicode streaming | 0.06 s | 12.36 s | 265 | 267 |
| Offline request cancellation | 0.12 s | 3.94 s | 35 | 36 |
| Live LLM text streaming | 4.60 s | 28.51 s | 2,521 | 1,083 |
| Live LLM tool calling | 6.79 s | 14.52 s | 682 | 359 |
| Live Markdown streaming | 9.21 s | 40.21 s | 4,817 | 1,803 |

The live integration tests used:

```text
Provider: Volcano Engine
Model: doubao-seed-2-1-pro-260915
```

The following behaviors were verified:

- Real LLM incremental text generation
- Real LangGraph tool execution
- Structured tool arguments and results
- Chinese and English text streaming
- Frontend request cancellation
- Markdown table rendering
- Python code syntax highlighting
- SSE completion marker handling

The measurements represent individual local test runs.

They are not controlled benchmarks or production
performance guarantees. Response length, configured
generation delays, model behavior, network conditions,
and frontend versions differ between test scenarios.

The request cancellation row records an interrupted
response rather than a completed generation.

## Verify Streaming with curl

Start the FastAPI application and run the following
command from Windows PowerShell:

```powershell
'{"message":"Explain FastAPI streaming.","mode":"offline","delay_ms":40}' | curl.exe -N -X POST "http://127.0.0.1:8000/api/chat" -H "Content-Type: application/json" --data-binary "@-"
```

The -N option disables curl output buffering.

Expected output:

```text
data: {"type":"start","session_id":"...","mode":"offline"}

data: {"type":"delta","content":"Y"}

data: {"type":"delta","content":"o"}

data: {"type":"delta","content":"u"}

...

data: [DONE]
```

The events should arrive incrementally rather than
appearing only after the entire response completes.

## Error Handling

Invalid request parameters return HTTP 422.

Errors occurring after the streaming response begins
are represented as SSE error events.

Internal stack traces are recorded in server logs
rather than included in client-facing error messages.

Client cancellation is handled through asynchronous
stream cleanup.

The application distinguishes completed, interrupted,
and failed requests in the frontend interface.

## Dependency Management

The repository includes two Python dependency files:

- requirements.txt: direct dependencies and version ranges.
- requirements-lock.txt: exact versions from the tested
  development environment.

Frontend libraries are hosted locally in static/vendor.

Their original license files and package metadata are
retained in static/vendor/licenses.

No external frontend CDN connection is required during
normal application use.

## Limitations

This application is a technical example rather
than a production deployment.

- Offline mode does not perform real model inference.
- Live mode requires valid credentials and a compatible model.
- The recorded live tests cover Volcano Engine only.
- Local tools do not generate actual multimedia assets.
- Conversation history is maintained by the frontend rather
  than a persistent server-side database.
- Authentication, distributed task scheduling, and production
  resource limits are outside the example scope.
- Frontend security filtering requires further auditing
  before production deployment.
- Performance measurements depend on the execution environment
  and external model service.
- Automated browser testing is not included in the current suite.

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


## Step by step local walkthrough

- Install the pinned dependencies from the project folder.
- Start Uvicorn and wait for the localhost address.
- Open the browser interface at the displayed address.
- Begin with Offline mode so no provider key is needed.
- Send a short prompt and observe text arriving in pieces.
- Try an image brief prompt to inspect tool events.
- Use Stop to cancel a request that is still running.
- Use Clear to reset the visible conversation.
- Try the Markdown sample to inspect formatted output.
- Select Live only after configuring a provider.
- Keep the server terminal open while using the page.
- Press Ctrl+C in that terminal to stop Uvicorn.
- Use another port if the default port is already occupied.
- Restart the process after changing environment settings.
- Offline output is illustrative and does not measure model quality.

## Request and response reference

### Request body example

The following body runs without a provider key because it selects Offline mode.

\x60\x60\x60json
{
  "message": "Create an image brief for a sportswear poster.",
  "messages": [],
  "session_id": null,
  "mode": "offline",
  "delay_ms": 40
}
\x60\x60\x60

### Field-by-field request guidance

- message contains the current user input.
- The request trims leading and trailing whitespace from message.
- A blank message is rejected during request validation.
- messages contains earlier user and assistant text.
- Each history item has a role and a content string.
- The accepted history roles are user and assistant.
- The history list has a maximum of twenty items.
- A history message cannot exceed the configured text length.
- session_id is optional and may be omitted.
- The server creates an identifier when the request has no session ID.
- A supplied session ID is a correlation value for logging and display.
- mode chooses Offline or Live processing.
- Offline is the default mode in the request schema.
- delay_ms controls pacing for the local Offline stream.
- Live mode does not use the Offline delay setting.
- Values outside the delay range are rejected before streaming.
- Unknown JSON fields follow Pydantic's model behavior.
- A validation error is returned before an SSE response begins.
- The request is sent as JSON with the application/json content type.
- The current interface constructs the body from its visible controls.

### Validation examples

| Example input | Expected handling |
| --- | --- |
| A nonempty message and Offline mode | Start an Offline stream |
| A nonempty message and Live mode | Try the configured model provider |
| A message containing only spaces | Reject the request |
| An absent message field | Reject the request |
| A message longer than 4,000 characters | Reject the request |
| More than twenty history items | Reject the request |
| A history role other than user or assistant | Reject the request |
| A delay of zero | Accept an immediate Offline stream |
| A negative delay | Reject the request |
| A delay greater than 500 | Reject the request |
| An unknown mode string | Reject the request |
| A session ID longer than one hundred characters | Reject the request |

### Example of a validation response

FastAPI returns a normal validation response when a request body is invalid.
The server has not opened a successful event stream in this case.

\x60\x60\x60json
{
  "detail": [
    {
      "loc": ["body", "message"],
      "msg": "Field required",
      "type": "missing"
    }
  ]
}
\x60\x60\x60

Field names and error details are generated by the installed FastAPI and
Pydantic versions. Check the response returned by the local server when
writing a client that depends on validation details.

## Reading the SSE stream

The response media type is text/event-stream. Events are sent as data records
separated by a blank line. The JSON event type identifies how the browser
should handle each record.

### Example start record

\x60\x60\x60text
data: {"type":"start","session_id":"local-session","mode":"offline"}

\x60\x60\x60

### Example text record

\x60\x60\x60text
data: {"type":"delta","content":"A response fragment"}

\x60\x60\x60

### Example tool call record

\x60\x60\x60text
data: {"type":"tool_call","id":"call-1","name":"create_image_brief","arguments":{"prompt":"A poster","style":"minimalist"}}

\x60\x60\x60

### Example tool result record

\x60\x60\x60text
data: {"type":"tool_result","name":"create_image_brief","content":"{\"status\":\"success\"}"}

\x60\x60\x60

### Example error and completion records

\x60\x60\x60text
data: {"type":"error","error":"Agent streaming failed. Check server configuration and logs."}

data: [DONE]

\x60\x60\x60

The examples illustrate event shapes. Identifiers, fragments, and full tool
arguments vary between calls. Clients should branch on type and tolerate
multiple text fragments and tool records in one response.

### Client handling checklist

- Read the response body as a byte stream.
- Decode bytes incrementally as UTF-8.
- Retain an unfinished text suffix between reads.
- Split records on the SSE blank-line delimiter.
- Ignore empty records.
- Remove the data prefix before parsing a JSON event.
- Treat the plain completion marker separately from JSON.
- Parse the remaining event data as JSON.
- Append delta content without inserting extra spaces.
- Keep tool arguments as structured JSON values.
- Display error events without exposing local server internals.
- Stop reading when the completion marker arrives.
- Close the reader when the user cancels the request.
- Avoid assuming that each network read contains exactly one event.
- Avoid assuming that one JSON event corresponds to one model token.
- Preserve event ordering when updating the user interface.
- Keep the session identifier available for local troubleshooting.

### Browser stream lifecycle

- The interface creates an AbortController for an active request.
- The controller signal is passed to the browser fetch call.
- Stop aborts the fetch request and closes the active reader.
- The server observes client disconnect or stream cancellation.
- The Python stream uses cleanup when iteration ends or is cancelled.
- The interface disables conflicting controls while the request is active.
- The Send control becomes available again after completion.
- The Clear control is disabled while a stream is active.
- A cancelled stream may not contain the normal completion marker.
- The browser should still clear its running state after an abort.
- Cancellation affects the current request rather than deleting old logs.
- Clearing the interface does not change provider configuration.

## Use a browser fetch client

The project interface uses Fetch and an AbortController to read the stream.
A custom client should decode bytes incrementally, preserve incomplete data
between reads, and split records on the blank-line delimiter.

- Parse each data line after a complete SSE record is assembled.
- Treat the completion marker as a special value.
- Parse JSON event objects only after removing the data prefix.
- Append delta content in order without adding extra spaces.
- Display tool calls separately from assistant prose.
- Keep the session ID available for troubleshooting.
- Stop reading if the request is aborted.
- Do not assume each network read contains one complete event.
- Do not assume one event equals one model token.
- Handle malformed JSON and an absent response body.

## Provider configuration walkthrough

### Prepare the local environment file

- Copy .env.example to .env in the project root.
- Choose exactly one provider in LLM_PROVIDER.
- Set the matching credential for the chosen provider.
- Verify the base URL expected by the provider account.
- Verify the model name is available to the account.
- Keep the credential in the local file or process environment.
- Do not commit the local .env file to a repository.
- Restart Uvicorn after changing configuration.
- Select Live in the browser after the server restarts.
- Use a short prompt to confirm the first Live call.

### Volcano Engine settings

- Set LLM_PROVIDER to volcano.
- Set VOLCANO_API_KEY to a usable Ark API key.
- Check VOLCANO_BASE_URL for the Ark endpoint used by the account.
- Set VOLCANO_MODEL_NAME to an accessible model identifier.
- VOLCANO_THINKING_ENABLED controls the provider thinking option.
- The provided example starts with thinking disabled.
- The provider is created when a Live request begins.
- A missing credential prevents the Live model from being created.
- The server logs provider errors for local diagnosis.
- The public stream returns a generic error event on failure.
- Do not copy the full key into terminal screenshots or issue reports.

### SiliconFlow settings

- Set LLM_PROVIDER to siliconflow.
- Set OPENAI_API_KEY to the SiliconFlow API key.
- Set OPENAI_BASE_URL to the compatible API endpoint.
- Set MODEL_NAME to a model supported by the account.
- The provider uses a ChatOpenAI compatible client.
- The API key variable keeps its OpenAI-compatible naming.
- The SiliconFlow provider is separate from Volcano configuration.
- The server log helps distinguish key, endpoint, and model failures.
- Confirm that the selected model supports streaming.
- Confirm that tool calls are supported for the intended agent behavior.

### Environment precedence and restart behavior

- The application loads .env from the extracted project directory.
- Existing process environment values take precedence over file values.
- A terminal session may retain values from an earlier experiment.
- Open a clean terminal if a stale variable is suspected.
- Editing .env does not reload an already running process.
- Stop and restart Uvicorn after environment changes.
- Keep a private backup of credentials outside the repository.
- The repository example contains blank credential placeholders.
- Never replace a real key with a value copied from a public example.
- Use the provider account dashboard to check access and remaining quota.

## Extend the local tools

The current project exposes a tool that creates a structured image brief and
another that returns project information. These functions return text results.
The image brief tool does not create an image file.

### Add a local tool

- Open app/tools/local_tools.py.
- Define a function with clear argument names and default values.
- Return a concise result that the agent can explain.
- Use a predictable JSON representation for structured results.
- Add the function to the TOOLS collection.
- Update the agent prompt if the tool needs a routing instruction.
- Add an Offline example if it should be visible without an API call.
- Check that the tool name in the stream matches its function name.
- Keep arguments small enough to display in the interface.
- Do not put secrets in tool arguments or results.

### Example local tool

This example follows the project's decorator and JSON return pattern.

\x60\x60\x60python
import json

from langchain_core.tools import tool


@tool
def summarize_request(topic: str) -> str:
    result = {
        "status": "success",
        "topic": topic,
        "summary": f"Local summary request for {topic}"
    }
    return json.dumps(result, ensure_ascii=False)
\x60\x60\x60

Register the function in the tools list before expecting the Live agent to use
it. The example is illustrative and does not modify the extracted project.

### Keep tool events understandable

- A tool call has an identifier that pairs it with a result.
- Tool arguments can arrive incrementally from a model stream.
- The stream processor buffers argument fragments.
- The processor emits one complete public tool call event.
- Duplicate fragments should not create duplicate visible calls.
- The interface displays arguments as a structured tool card.
- The tool result is shown separately from assistant prose.
- A tool call does not guarantee that an external action happened.
- Explain the result in ordinary assistant text after the tool returns.
- Avoid making a tool name the only description of its effect.

## Customize the user interface

### Prompt samples

- Sample prompts are buttons in the static interface.
- A sample prompt fills or sends a known local example.
- Keep examples short enough to inspect during a quick demo.
- Use an image or poster prompt to see the local tool example.
- Use a Markdown request to inspect headings, tables, and code blocks.
- Use a project question to inspect the project information tool.
- The Offline agent uses keyword matching for illustrative tool routing.
- Offline routing is deterministic example logic rather than model reasoning.
- Live routing depends on the selected model and system prompt.

### Display modes

- Markdown rendering requires the bundled Markdown and sanitizer libraries.
- The interface falls back to plain text if those libraries are unavailable.
- Markdown output is sanitized before being inserted into the page.
- The event log is separate from the rendered assistant answer.
- The tool panel is separate from both the event log and the answer.
- Response scrolling follows new content when auto-scroll is enabled.
- Users can inspect earlier output by disabling auto-scroll.
- The interface limits the displayed event log size.
- The copy action uses the current assistant response.
- Clearing the page resets the visible counters and tool cards.

### Basic visual troubleshooting

- Confirm that static files load from the same local server.
- Open the browser developer console for failed asset requests.
- Reload after restarting the application.
- Confirm the page URL uses the server port shown by Uvicorn.
- Markdown output may appear as plain text when vendor assets are absent.
- A slow first page load may occur while browser assets are cached.
- Check that a browser extension is not blocking local scripts.
- Use a private browser window to compare behavior without extensions.

## Manual verification guide

Use these checks after changing the request schema or stream processor.

| Check | Action | Expected result |
| --- | --- | --- |
| Server health | Open the health route | JSON reports an ok service status |
| Home page | Open the root path | Browser interface loads |
| Offline text | Send a general question | Text deltas arrive before completion |
| Offline tool | Ask for an image brief | Tool call and tool result are visible |
| Markdown sample | Request a table and code block | Markdown elements render when assets are available |
| Empty prompt | Send whitespace only through an API client | Request validation rejects the body |
| History | Send one prior user message | Current request includes the history |
| Long history | Send more than the allowed number of items | Request validation rejects the body |
| Unsupported mode | Send an unrecognized mode | Request validation rejects the body |
| Live without key | Select Live without a credential | Stream reports a generic error and server logs details |
| Stop action | Stop during an Offline stream | Browser returns to an idle state |
| Clear action | Clear after a completed response | Visible messages and counters reset |
| Health docs | Open Swagger and ReDoc | Locally bundled documentation pages load |

These are manual checks. The automated suite remains the source of repeatable
regression checks for the routes, stream processor, configuration, and assets.

## Common integration patterns

### A browser conversation

- Keep prior messages in browser state while the page remains open.
- Include prior user and assistant messages in the next request.
- Keep the history within the API's maximum size.
- The server does not create a durable conversation database.
- A session identifier correlates one stream and its log entries.
- A session identifier alone does not persist messages.
- Clear the browser state when starting a separate conversation.
- Do not include tool result internals as assistant text.
- Avoid sending messages belonging to a different user session.

### A server-side API consumer

- Send the same JSON shape accepted by the chat route.
- Treat the response body as an event stream rather than a JSON document.
- Keep a timeout suitable for a long-running model call.
- Handle validation errors before starting stream parsing.
- Handle cancellation when the calling process exits.
- Write event logs without storing credentials.
- Retry only when the caller can safely start a new generation.
- Do not concatenate multiple sessions into one event parser.
- Use a new session identifier for unrelated requests.

### Reverse proxy notes

- SSE requires streaming through every hop between the client and server.
- A proxy can buffer output even when the application sends events promptly.
- Disable proxy buffering for the chat route when the proxy supports it.
- Preserve the text/event-stream content type.
- Avoid response compression settings that delay small chunks.
- Set an idle timeout that accommodates the model provider response.
- Forward client disconnects so the application can cancel the stream.
- The local example does not include a reverse proxy configuration.
- Test the actual hosting path because local curl behavior can differ.

## Frequently asked questions

### Does Offline mode call a language model?

No. It produces local example output through the shared stream processor.

### Does the image brief tool render a picture?

No. It returns a structured text description.

### Does the session ID save a conversation?

No. It correlates a stream and does not persist message history.

### Can Live mode use another provider?

The project currently includes Volcano Engine and SiliconFlow.

### Why is the server error generic?

Provider responses and stack traces remain in server logs rather than the UI.

### Why are there multiple delta events?

The response is emitted incrementally as text becomes available.

### Why does Stop sometimes omit the final marker?

A cancelled connection may close before a normal completion event is sent.

### Are Swagger and ReDoc assets fetched from a CDN?

The application serves the bundled documentation assets locally.

### Can the API accept more than twenty history messages?

No. The request schema limits the history size.

### What does a custom tool need?

It must be registered with the agent and return a result the stream can expose.

### Is the sample ready for public deployment?

Review authentication, rate limits, secrets, network exposure, and logging first.

## Change review checklist

- Verify the API request schema and browser body agree.
- Verify the response content type remains text/event-stream.
- Verify the start event is emitted before the agent begins.
- Verify ordinary text still arrives through delta events.
- Verify tool-call fragments are assembled before emission.
- Verify a tool result stays paired with its call identifier.
- Verify errors do not expose provider secrets.
- Verify the completion marker is emitted for normal completed streams.
- Verify cancellation closes the stream generator.
- Verify the browser handles Stop while a request is active.
- Verify Offline mode still works without a credential.
- Verify Live mode selects the configured provider.
- Verify local API documentation assets are reachable.
- Verify new configuration has a safe default.
- Verify README examples match actual route behavior.

## Contributing

Include a reproduction for changes to SSE events or cancellation. Before
submitting a pull request, run `python -m pytest -q` in the virtual environment.

## License

No repository-wide code license is declared. Bundled libraries retain their
upstream licenses. [Third-party licenses](static/vendor/licenses/)

const $ = (id) => document.getElementById(id);

// ==================================================
// 1. DOM Elements
// ==================================================

const messageInput = $("message");
const modeInput = $("mode");
const speedInput = $("speed");

const sendButton = $("sendButton");
const stopButton = $("stopButton");
const clearButton = $("clearButton");
const copyButton = $("copyButton");

const output = $("output");
const responseScroll = $("responseScroll");
const streamCursor = $("streamCursor");
const autoScroll = $("autoScroll");

const toolOutput = $("toolOutput");
const toolCount = $("toolCount");

const eventLog = $("eventLog");
const renderMode = $("renderMode");

const statusElement = $("status");
const firstTokenElement = $("firstToken");
const elapsedElement = $("elapsed");
const charactersElement = $("characters");
const eventsElement = $("events");


// ==================================================
// 2. Application State
// ==================================================

let controller = null;

let sessionId = null;

let history = [];

let lastAnswer = "";

let renderTimer = null;

const toolCards = new Map();

const RENDER_INTERVAL = 80;

const MAX_LOG_EVENTS = 2000;

const MAX_HISTORY_MESSAGES = 20;


// ==================================================
// 3. Markdown Configuration
// ==================================================

const markdownAvailable = Boolean(
    window.marked &&
    typeof window.marked.parse === "function" &&
    window.DOMPurify &&
    window.DOMPurify.isSupported
);

if (!markdownAvailable) {

    renderMode.textContent =
        "Plain text — Markdown libraries unavailable";

} else {

    renderMode.textContent =
        "Safe Markdown rendering";

}


// ==================================================
// 4. UI Status Management
// ==================================================

function setStatus(text, className = "") {

    statusElement.textContent = text;

    statusElement.className =
        `status ${className}`;

}


function setRunning(running) {

    sendButton.disabled = running;

    stopButton.disabled = !running;

    clearButton.disabled = running;

    messageInput.disabled = running;

    modeInput.disabled = running;

    speedInput.disabled =
        running || modeInput.value === "live";

    streamCursor.hidden = !running;

    copyButton.disabled = !lastAnswer;

    document
        .querySelectorAll(".example")
        .forEach(button => {
            button.disabled = running;
        });

}


function cancelScheduledRender() {

    if (renderTimer !== null) {

        clearTimeout(renderTimer);

        renderTimer = null;

    }

}


function resetDisplay() {

    cancelScheduledRender();

    lastAnswer = "";

    output.replaceChildren();

    output.classList.remove("plain-text");

    eventLog.replaceChildren();

    toolOutput.replaceChildren();

    const placeholder =
        document.createElement("p");

    placeholder.className = "placeholder";

    placeholder.textContent =
        "No tools called yet.";

    toolOutput.appendChild(placeholder);

    toolCards.clear();

    toolCount.textContent = "0";

    firstTokenElement.textContent = "--";

    elapsedElement.textContent = "0.00s";

    charactersElement.textContent = "0";

    eventsElement.textContent = "0";

    copyButton.disabled = true;

    copyButton.textContent = "Copy";

    responseScroll.scrollTop = 0;

    eventLog.scrollTop = 0;

    streamCursor.hidden = true;

}


function formatTime(milliseconds) {

    return (
        milliseconds / 1000
    ).toFixed(2) + "s";

}


// ==================================================
// 5. Scrolling
// ==================================================

function isNearBottom(element, threshold = 80) {

    return (
        element.scrollHeight
        - element.scrollTop
        - element.clientHeight
    ) <= threshold;

}


function scrollResponseToBottom() {

    responseScroll.scrollTop =
        responseScroll.scrollHeight;

}


function scrollLogToBottom() {

    eventLog.scrollTop =
        eventLog.scrollHeight;

}


autoScroll.addEventListener(
    "change",
    () => {

        if (autoScroll.checked) {

            scrollResponseToBottom();

        }

    }
);


// ==================================================
// 6. Safe Markdown Rendering
// ==================================================

function createSafeMarkdownFragment(markdown) {

    const html = window.marked.parse(
        markdown,
        {
            gfm: true,
            breaks: false,
            async: false
        }
    );

    // Treat model-generated HTML as untrusted input.
    // Only allow tags required for text Markdown.

    const fragment = window.DOMPurify.sanitize(
        html,
        {
            RETURN_DOM_FRAGMENT: true,

            ALLOWED_TAGS: [

                "h1", "h2", "h3",
                "h4", "h5", "h6",

                "p", "br", "hr",

                "strong", "b",
                "em", "i", "del", "s",

                "ul", "ol", "li",

                "blockquote",

                "pre", "code",

                "table", "thead", "tbody",
                "tfoot", "tr", "th", "td",

                "a", "span"

            ],

            ALLOWED_ATTR: [

                "href",
                "title",
                "class",
                "start",
                "align"

            ],

            ALLOW_DATA_ATTR: false,

            ALLOW_ARIA_ATTR: false,

            FORBID_TAGS: [

                "script",
                "style",
                "iframe",
                "object",
                "embed",
                "form",
                "input",
                "img",
                "svg",
                "math"

            ],

            FORBID_ATTR: [

                "style",
                "id",
                "name",
                "src",
                "srcset"

            ]

        }
    );

    return fragment;

}


function normalizeMarkdownClasses(fragment) {

    // Remove model-supplied CSS classes.
    // Keep only valid code language markers.

    fragment
        .querySelectorAll("[class]")
        .forEach(element => {

            if (
                element.tagName.toLowerCase()
                !== "code"
            ) {

                element.removeAttribute("class");

                return;

            }

            const languageClass = Array.from(
                element.classList
            ).find(className =>

                /^language-[a-zA-Z0-9_+-]+$/.test(
                    className
                )

            );

            if (languageClass) {

                element.className = languageClass;

            } else {

                element.removeAttribute("class");

            }

        });

}


function secureMarkdownLinks(fragment) {

    fragment
        .querySelectorAll("a")
        .forEach(link => {

            const href =
                link.getAttribute("href") || "";

            try {

                // Only allow absolute HTTP/HTTPS links.
                // Relative links and executable schemes
                // are not used in model output.

                const url = new URL(href);

                if (
                    url.protocol !== "https:"
                    && url.protocol !== "http:"
                ) {

                    link.removeAttribute("href");

                    return;

                }

                link.setAttribute(
                    "href",
                    url.href
                );

                link.setAttribute(
                    "target",
                    "_blank"
                );

                link.setAttribute(
                    "rel",
                    "noopener noreferrer"
                );

            } catch (_) {

                link.removeAttribute("href");

            }

        });

}


function wrapMarkdownTables(fragment) {

    fragment
        .querySelectorAll("table")
        .forEach(table => {

            const wrapper =
                document.createElement("div");

            wrapper.className =
                "table-wrapper";

            table.parentNode.insertBefore(
                wrapper,
                table
            );

            wrapper.appendChild(table);

        });

}


function highlightCodeBlocks() {

    if (
        !window.hljs ||
        typeof window.hljs.highlightElement
        !== "function"
    ) {

        return;

    }

    output
        .querySelectorAll("pre code")
        .forEach(block => {

            const languageClass = Array.from(
                block.classList
            ).find(className =>

                className.startsWith(
                    "language-"
                )

            );

            // Do not guess the language of
            // unlabelled code blocks.

            if (!languageClass) {

                return;

            }

            const language =
                languageClass.slice(9);

            if (
                !window.hljs.getLanguage(
                    language
                )
            ) {

                return;

            }

            try {

                window.hljs.highlightElement(
                    block
                );

            } catch (error) {

                console.warn(
                    "Code highlighting failed:",
                    error
                );

            }

        });

}


function renderAnswer(finalRender = false) {

    const shouldScroll = (
        autoScroll.checked &&
        isNearBottom(responseScroll)
    );

    if (!lastAnswer) {

        output.replaceChildren();

        return;

    }

    try {

        if (!markdownAvailable) {

            output.classList.add(
                "plain-text"
            );

            output.textContent = lastAnswer;

        } else {

            output.classList.remove(
                "plain-text"
            );

            const fragment =
                createSafeMarkdownFragment(
                    lastAnswer
                );

            normalizeMarkdownClasses(
                fragment
            );

            secureMarkdownLinks(
                fragment
            );

            wrapMarkdownTables(
                fragment
            );

            output.replaceChildren(
                fragment
            );

            // Syntax highlighting is applied after
            // streaming completes or is stopped.
            // This avoids highlighting incomplete code
            // on every received message chunk.

            if (finalRender) {

                highlightCodeBlocks();

            }

        }

    } catch (error) {

        console.warn(
            "Markdown rendering failed:",
            error
        );

        // Always fall back to safe plain text.
        output.classList.add("plain-text");

        output.textContent = lastAnswer;

    }

    if (shouldScroll) {

        scrollResponseToBottom();

    }

    copyButton.disabled = !lastAnswer;

}


function scheduleRender() {

    if (renderTimer !== null) {

        return;

    }

    renderTimer = setTimeout(
        () => {

            renderTimer = null;

            renderAnswer(false);

        },
        RENDER_INTERVAL
    );

}


function flushRender() {

    cancelScheduledRender();

    renderAnswer(true);

}


// ==================================================
// 7. SSE Event Log
// ==================================================

function appendLog(raw) {

    const shouldScroll =
        isNearBottom(eventLog);

    const textNode =
        document.createTextNode(
            `data: ${raw}\n\n`
        );

    eventLog.appendChild(
        textNode
    );

    // Limit developer-console memory usage.
    // The received event counter still counts
    // every event, not just the retained logs.

    while (
        eventLog.childNodes.length
        > MAX_LOG_EVENTS
    ) {

        eventLog.removeChild(
            eventLog.firstChild
        );

    }

    if (shouldScroll) {

        scrollLogToBottom();

    }

}


// ==================================================
// 8. Tool Execution Rendering
// ==================================================

function formatContent(content) {

    if (typeof content === "string") {

        try {

            return JSON.stringify(
                JSON.parse(content),
                null,
                2
            );

        } catch (_) {

            return content;

        }

    }

    const result = JSON.stringify(
        content,
        null,
        2
    );

    return result ?? String(content);

}


function getToolCard(id, name = "Tool") {

    if (toolCards.has(id)) {

        return toolCards.get(id);

    }

    const placeholder =
        toolOutput.querySelector(
            ".placeholder"
        );

    if (placeholder) {

        placeholder.remove();

    }

    const card =
        document.createElement("div");

    card.className = "tool-card";

    const header =
        document.createElement("div");

    header.className =
        "tool-card-header";

    const title =
        document.createElement("div");

    title.className =
        "tool-title";

    title.textContent = name;

    const status =
        document.createElement("div");

    status.className =
        "tool-status";

    status.textContent =
        "Executing";

    header.append(
        title,
        status
    );

    const argumentsLabel =
        document.createElement("div");

    argumentsLabel.className =
        "tool-label";

    argumentsLabel.textContent =
        "Arguments";

    const argumentsView =
        document.createElement("pre");

    const resultLabel =
        document.createElement("div");

    resultLabel.className =
        "tool-label";

    resultLabel.textContent =
        "Result";

    const resultView =
        document.createElement("pre");

    resultView.textContent =
        "Waiting for tool result...";

    card.append(
        header,
        argumentsLabel,
        argumentsView,
        resultLabel,
        resultView
    );

    toolOutput.appendChild(card);

    const entry = {

        title,
        status,
        argumentsView,
        resultView,

        finished: false

    };

    toolCards.set(
        id,
        entry
    );

    toolCount.textContent =
        String(toolCards.size);

    return entry;

}


function handleToolCall(event) {

    if (!event.id) {

        return;

    }

    const card = getToolCard(
        event.id,
        event.name || "Tool"
    );

    card.title.textContent =
        event.name || "Tool";

    card.status.textContent =
        "Executing";

    card.status.className =
        "tool-status";

    card.argumentsView.textContent =
        formatContent(
            event.arguments
        );

}


function handleToolResult(event) {

    if (!event.tool_call_id) {

        return;

    }

    const card = getToolCard(
        event.tool_call_id
    );

    let failed =
        event.status === "error";

    // Some tools return an application-level
    // error inside their JSON content.

    try {

        const result = (
            typeof event.content === "string"
                ? JSON.parse(event.content)
                : event.content
        );

        if (
            result &&
            (
                result.status === "error"
                || result.status === "failed"
            )
        ) {

            failed = true;

        }

    } catch (_) {

        // Non-JSON tool results are supported.

    }

    card.status.textContent =
        failed ? "Failed" : "Completed";

    card.status.className =
        failed
            ? "tool-status error"
            : "tool-status completed";

    card.resultView.textContent =
        formatContent(
            event.content
        );

    card.finished = true;

}


function markUnfinishedTools(label) {

    for (const card of toolCards.values()) {

        if (card.finished) {

            continue;

        }

        card.status.textContent = label;

        card.status.className =
            "tool-status stopped";

        card.finished = true;

    }

}


// ==================================================
// 9. SSE Message Parser
// ==================================================

function parseSSEBlock(block) {

    const dataLines = [];

    for (
        const line of block.split(/\r?\n/)
    ) {

        if (
            !line.startsWith("data:")
        ) {

            continue;

        }

        let value = line.slice(5);

        if (
            value.startsWith(" ")
        ) {

            value = value.slice(1);

        }

        dataLines.push(value);

    }

    if (!dataLines.length) {

        return null;

    }

    return dataLines.join("\n");

}


// ==================================================
// 10. Main Streaming Request
// ==================================================

async function startStreaming() {

    if (controller) {

        return;

    }

    const message =
        messageInput.value.trim();

    if (!message) {

        setStatus(
            "Please enter a message.",
            "error"
        );

        return;

    }

    const mode =
        modeInput.value;

    resetDisplay();

    controller =
        new AbortController();

    setRunning(true);

    setStatus(
        "Connecting...",
        "streaming"
    );

    let reader = null;

    let buffer = "";

    let firstTextReceived = false;

    let completed = false;

    let eventCount = 0;

    let characterCount = 0;

    const startTime =
        performance.now();

    const clock = setInterval(
        () => {

            elapsedElement.textContent =
                formatTime(
                    performance.now()
                    - startTime
                );

        },
        100
    );

    try {

        const response = await fetch(
            "/api/chat",
            {
                method: "POST",

                headers: {

                    "Content-Type":
                        "application/json",

                    "Accept":
                        "text/event-stream"

                },

                body: JSON.stringify({

                    message,

                    messages:
                        history.slice(
                            -MAX_HISTORY_MESSAGES
                        ),

                    session_id:
                        sessionId,

                    mode,

                    delay_ms:
                        Number(
                            speedInput.value
                        )

                }),

                signal:
                    controller.signal

            }
        );

        if (!response.ok) {

            throw new Error(
                `HTTP ${response.status}`
            );

        }

        const contentType =
            response.headers.get(
                "content-type"
            ) || "";

        if (
            !contentType.includes(
                "text/event-stream"
            )
        ) {

            throw new Error(
                "Unexpected response content type."
            );

        }

        if (!response.body) {

            throw new Error(
                "ReadableStream is unavailable."
            );

        }

        reader =
            response.body.getReader();

        const decoder =
            new TextDecoder("utf-8");

        setStatus(
            "Streaming...",
            "streaming"
        );

        // Process one complete SSE data event.

        function handleEvent(raw) {

            appendLog(raw);

            eventCount++;

            eventsElement.textContent =
                String(eventCount);

            if (
                raw.trim() === "[DONE]"
            ) {

                completed = true;

                return;

            }

            const event =
                JSON.parse(raw);

            switch (event.type) {

                case "start":

                    sessionId =
                        event.session_id;

                    break;

                case "delta":

                    if (
                        typeof event.content
                        !== "string"
                        || !event.content
                    ) {

                        break;

                    }

                    if (!firstTextReceived) {

                        firstTextReceived = true;

                        firstTokenElement.textContent =
                            formatTime(
                                performance.now()
                                - startTime
                            );

                    }

                    lastAnswer +=
                        event.content;

                    // Count Unicode code points
                    // instead of UTF-16 code units.

                    characterCount +=
                        Array.from(
                            event.content
                        ).length;

                    charactersElement.textContent =
                        String(characterCount);

                    copyButton.disabled = false;

                    // Render the first chunk immediately.
                    // Throttle subsequent Markdown renders.

                    if (
                        output.childNodes.length === 0
                    ) {

                        renderAnswer(false);

                    } else {

                        scheduleRender();

                    }

                    break;

                case "tool_call":

                    handleToolCall(event);

                    break;

                case "tool_result":

                    handleToolResult(event);

                    break;

                case "error":

                    throw new Error(

                        event.error

                        || event.message

                        || "Streaming failed."

                    );

                default:

                    // Unknown event types remain
                    // available in the raw SSE log.
                    break;

            }

        }

        // Consume complete SSE blocks from the buffer.
        // Supports LF and CRLF event separators.

        function consumeBuffer() {

            while (!completed) {

                const match =
                    /\r?\n\r?\n/.exec(buffer);

                if (!match) {

                    break;

                }

                const boundary =
                    match.index;

                const block =
                    buffer.slice(
                        0,
                        boundary
                    );

                buffer =
                    buffer.slice(

                        boundary
                        + match[0].length

                    );

                const raw =
                    parseSSEBlock(
                        block
                    );

                if (raw === null) {

                    continue;

                }

                handleEvent(raw);

            }

        }

        // Read HTTP response chunks incrementally.

        while (!completed) {

            const {
                done,
                value
            } = await reader.read();

            if (done) {

                buffer +=
                    decoder.decode();

                consumeBuffer();

                break;

            }

            buffer += decoder.decode(
                value,
                {
                    stream: true
                }
            );

            consumeBuffer();

        }

        if (!completed) {

            throw new Error(
                "Stream ended before [DONE]."
            );

        }

        // Store successful responses in client-side
        // conversation history.

        history.push(

            {
                role: "user",
                content: message
            },

            {
                role: "assistant",

                content: Array.from(
                    lastAnswer
                )
                    .slice(0, 4000)
                    .join("")
            }

        );

        history = history.slice(
            -MAX_HISTORY_MESSAGES
        );

        markUnfinishedTools(
            "Result unavailable"
        );

        setStatus(
            "Completed",
            "completed"
        );

    } catch (error) {

        if (
            error.name === "AbortError"
        ) {

            setStatus(
                "Stopped",
                "stopped"
            );

            markUnfinishedTools(
                "Interrupted"
            );

        } else {

            setStatus(
                `Error: ${error.message}`,
                "error"
            );

            markUnfinishedTools(
                "Stream interrupted"
            );

            console.error(
                "Streaming error:",
                error
            );

        }

    } finally {

        clearInterval(clock);

        // Render all remaining text and highlight
        // completed code blocks.

        flushRender();

        streamCursor.hidden = true;

        if (reader) {

            try {

                await reader.cancel();

            } catch (_) {

                // Stream may already be closed.

            }

            try {

                reader.releaseLock();

            } catch (_) {

                // Reader may already be released.

            }

        }

        elapsedElement.textContent =
            formatTime(
                performance.now()
                - startTime
            );

        controller = null;

        setRunning(false);

    }

}


// ==================================================
// 11. Copy Answer
// ==================================================

async function copyAnswer() {

    if (!lastAnswer) {

        return;

    }

    try {

        await navigator.clipboard.writeText(
            lastAnswer
        );

        copyButton.textContent =
            "Copied!";

    } catch (error) {

        copyButton.textContent =
            "Copy failed";

        console.warn(
            "Clipboard operation failed:",
            error
        );

    }

    setTimeout(
        () => {

            copyButton.textContent =
                "Copy";

        },
        1500
    );

}


// ==================================================
// 12. Event Listeners
// ==================================================

sendButton.addEventListener(
    "click",
    startStreaming
);


stopButton.addEventListener(
    "click",
    () => {

        if (controller) {

            controller.abort();

        }

    }
);


clearButton.addEventListener(
    "click",
    () => {

        if (controller) {

            return;

        }

        resetDisplay();

        history = [];

        sessionId = null;

        setStatus("Ready");

    }
);


copyButton.addEventListener(
    "click",
    copyAnswer
);


modeInput.addEventListener(
    "change",
    () => {

        if (controller) {

            return;

        }

        sessionId = null;

        history = [];

        resetDisplay();

        speedInput.disabled =
            modeInput.value === "live";

        setStatus("Ready");

    }
);


document
    .querySelectorAll(".example")
    .forEach(button => {

        button.addEventListener(
            "click",
            () => {

                messageInput.value =
                    button.dataset.message;

                messageInput.focus();

            }
        );

    });


messageInput.addEventListener(
    "keydown",
    event => {

        if (
            (event.ctrlKey || event.metaKey)
            && event.key === "Enter"
            && !controller
        ) {

            event.preventDefault();

            startStreaming();

        }

    }
);


// ==================================================
// 13. Initialization
// ==================================================

setRunning(false);

setStatus("Ready");
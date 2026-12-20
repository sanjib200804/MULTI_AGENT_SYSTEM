const BASE_URL = (import.meta.env.VITE_SERVER_URL || "").replace(/\/$/, "");

/**
 * Parse SSE frames from a text buffer, returning parsed events and remaining buffer.
 * @param {string} buffer
 */
export function parseSseFrames(buffer) {
  const frames = buffer.split("\n\n");
  const remainder = frames.pop() || "";
  const events = [];

  for (const frame of frames) {
    for (const line of frame.split("\n")) {
      const trimmed = line.trim();
      if (!trimmed.startsWith("data:")) continue;
      const rawJson = trimmed.slice(5).trim();
      if (!rawJson) continue;
      try {
        events.push(JSON.parse(rawJson));
      } catch {
        // Ignore malformed SSE JSON frames
      }
    }
  }
  return { events, remainder };
}

/**
 * Stream SSE from POST /api/agent/stream with requestAnimationFrame delta batching.
 */
export async function streamAgent({ formData, signal, handlers = {} }) {
  const response = await fetch(`${BASE_URL}/api/agent/stream`, {
    method: "POST",
    body: formData,
    credentials: "include",
    signal,
  });

  if (!response.ok || !response.body) {
    const errText = await response.text().catch(() => "");
    throw new Error(errText || `Stream failed (${response.status})`);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  let pendingTokens = "";
  let rafId = null;

  const flushTokens = () => {
    rafId = null;
    if (pendingTokens) {
      const chunk = pendingTokens;
      pendingTokens = "";
      handlers.onToken?.(chunk);
    }
  };

  const scheduleFlush = () => {
    if (rafId !== null) return;
    if (typeof requestAnimationFrame === "function") {
      rafId = requestAnimationFrame(flushTokens);
    } else {
      flushTokens();
    }
  };

  const dispatch = (evt) => {
    switch (evt.type) {
      case "run.started":
        handlers.onRunStarted?.(evt);
        break;
      case "token":
        if (evt.delta) {
          pendingTokens += evt.delta;
          scheduleFlush();
        }
        break;
      case "tool.call":
        handlers.onToolCall?.(evt);
        break;
      case "tool.output":
        handlers.onToolOutput?.(evt);
        break;
      case "tool.result":
        handlers.onToolResult?.(evt);
        break;
      case "tool.approval_required":
        handlers.onApproval?.(evt);
        break;
      case "plan.update":
        handlers.onPlanUpdate?.(evt);
        break;
      case "artifact.update":
        handlers.onArtifact?.(evt);
        break;
      case "run.completed":
        flushTokens();
        handlers.onCompleted?.(evt);
        break;
      case "run.error":
        flushTokens();
        handlers.onError?.(evt);
        break;
      default:
        break;
    }
  };

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const { events, remainder } = parseSseFrames(buffer);
    buffer = remainder;
    for (const evt of events) dispatch(evt);
  }
  flushTokens();
}

/**
 * Create a WebSocket with exponential backoff reconnect.
 */
export function createReconnectingWebSocket(url, { onMessage, onOpen, onClose, maxRetries = 5 } = {}) {
  let ws = null;
  let retries = 0;
  let closedByUser = false;
  let timer = null;

  const connect = () => {
    ws = new WebSocket(url);
    ws.onopen = () => {
      retries = 0;
      onOpen?.();
    };
    ws.onmessage = (e) => onMessage?.(e.data);
    ws.onclose = () => {
      onClose?.();
      if (!closedByUser && retries < maxRetries) {
        const delay = Math.min(1000 * 2 ** retries, 15000);
        retries += 1;
        timer = setTimeout(connect, delay);
      }
    };
  };

  connect();

  return {
    send: (data) => ws?.readyState === WebSocket.OPEN && ws.send(data),
    close: () => {
      closedByUser = true;
      if (timer) clearTimeout(timer);
      ws?.close();
    },
  };
}

const BASE_URL = (import.meta.env.VITE_SERVER_URL || "").replace(/\/$/, "");

/**
 * Stream Server-Sent Events from POST /api/agent/stream.
 * Supports AbortController cancellation and structured callbacks.
 */
export async function streamAgent({
  formData,
  signal,
  onRunStarted,
  onToken,
  onToolCall,
  onToolResult,
  onArtifact,
  onCompleted,
  onError,
}) {
  const response = await fetch(`${BASE_URL}/api/agent/stream`, {
    method: "POST",
    body: formData,
    credentials: "include",
    signal,
  });

  if (!response.ok || !response.body) {
    const errText = await response.text().catch(() => "");
    throw new Error(errText || `Stream request failed with status ${response.status}`);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  const dispatchEvent = (evt) => {
    switch (evt.type) {
      case "run.started":
        onRunStarted?.(evt);
        break;
      case "token":
        if (evt.delta) onToken?.(evt.delta, evt);
        break;
      case "tool.call":
        onToolCall?.(evt);
        break;
      case "tool.result":
        onToolResult?.(evt);
        break;
      case "artifact.update":
        onArtifact?.(evt);
        break;
      case "run.completed":
        onCompleted?.(evt);
        break;
      case "run.error":
        onError?.(evt);
        break;
      default:
        break;
    }
  };

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const frames = buffer.split("\n\n");
    buffer = frames.pop() || "";

    for (const frame of frames) {
      const lines = frame.split("\n");
      for (const line of lines) {
        const trimmed = line.trim();
        if (!trimmed.startsWith("data:")) continue;
        const rawJson = trimmed.slice(5).trim();
        if (!rawJson) continue;
        try {
          const evt = JSON.parse(rawJson);
          dispatchEvent(evt);
        } catch (parseErr) {
          console.warn("Malformed SSE event:", rawJson, parseErr);
        }
      }
    }
  }
}

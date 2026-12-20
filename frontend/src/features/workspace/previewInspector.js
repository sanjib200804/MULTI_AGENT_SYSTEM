/**
 * Build a structured click-to-edit payload for the agent.
 */
export function buildClickToEditPayload({ selector, sourceHint = "", prompt }) {
  return {
    type: "click_to_edit",
    selector: selector || "body",
    sourceHint,
    prompt: (prompt || "").trim(),
  };
}

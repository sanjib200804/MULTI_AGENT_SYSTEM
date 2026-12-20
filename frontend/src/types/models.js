/**
 * @typedef {"user" | "assistant" | "system"} MessageRole
 *
 * @typedef {Object} ToolCall
 * @property {string} id
 * @property {string} name
 * @property {Object} [args]
 * @property {"pending" | "running" | "done" | "error"} status
 * @property {string} [output]
 * @property {number} [durationMs]
 *
 * @typedef {Object} PlanStep
 * @property {string} id
 * @property {string} title
 * @property {"pending" | "running" | "done" | "failed"} status
 *
 * @typedef {Object} Approval
 * @property {string} id
 * @property {string} toolName
 * @property {string} [command]
 * @property {string} [diff]
 * @property {"low" | "medium" | "high"} risk
 * @property {"pending" | "approved" | "rejected"} status
 *
 * @typedef {Object} Verification
 * @property {"tests" | "lint" | "typecheck" | "build"} kind
 * @property {"pass" | "fail" | "running"} status
 * @property {number} [retries]
 * @property {string} [evidence]
 *
 * @typedef {Object} Message
 * @property {string} id
 * @property {MessageRole} role
 * @property {string} content
 * @property {ToolCall[]} [toolCalls]
 * @property {PlanStep[]} [plan]
 * @property {Approval[]} [approvals]
 * @property {Verification[]} [verifications]
 * @property {string} [createdAt]
 *
 * @typedef {Object} Run
 * @property {string} id
 * @property {"idle" | "running" | "completed" | "stopped" | "error"} status
 * @property {number} [tokensUsed]
 * @property {number} [costUsd]
 *
 * @typedef {Object} TeamTask
 * @property {string} id
 * @property {string} title
 * @property {"backlog" | "running" | "blocked" | "review" | "done"} column
 * @property {string} assignee
 *
 * @typedef {Object} Checkpoint
 * @property {string} id
 * @property {string} label
 * @property {string} createdAt
 * @property {number} [costUsd]
 *
 * @typedef {Object} Memory
 * @property {string} id
 * @property {"decision" | "preference" | "lesson"} kind
 * @property {string} content
 */

export {};

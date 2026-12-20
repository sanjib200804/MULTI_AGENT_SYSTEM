import { useRef, useCallback } from "react";
import { streamAgent } from "../utils/agentStream";
import { api } from "../lib/api";

/**
 * Hook encapsulating SSE agent streaming, abort, and mid-run steering.
 */
export function useAgentStream() {
  const abortControllerRef = useRef(null);

  const stop = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
  }, []);

  const createController = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    const controller = new AbortController();
    abortControllerRef.current = controller;
    return controller;
  }, []);

  const clearController = useCallback((controller) => {
    if (!controller || abortControllerRef.current === controller) {
      abortControllerRef.current = null;
    }
  }, []);

  const startStream = useCallback(async (options) => {
    return streamAgent(options);
  }, []);

  const steer = useCallback(async (runId, instruction) => {
    if (!runId || !instruction) return null;
    return api.steerRun(runId, instruction);
  }, []);

  return {
    stop,
    createController,
    clearController,
    startStream,
    steer,
  };
}

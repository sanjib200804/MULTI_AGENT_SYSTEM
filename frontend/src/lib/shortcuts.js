import { useEffect } from "react";

export const SHORTCUT_LIST = [
  { keys: "Cmd/Ctrl + K", label: "Open Command Palette" },
  { keys: "Esc", label: "Stop active run / Close modal" },
  { keys: "Cmd/Ctrl + Enter", label: "Send message" },
  { keys: "Cmd/Ctrl + B", label: "Toggle sidebar" },
  { keys: "Cmd/Ctrl + J", label: "Toggle terminal" },
  { keys: "?", label: "Show keyboard shortcuts" },
];

/**
 * Register global keyboard shortcuts for the Agentra workspace.
 */
export function useGlobalShortcuts({
  onCommandPalette,
  onToggleSidebar,
  onToggleTerminal,
  onStopRun,
  onShowHelp,
}) {
  useEffect(() => {
    const onKeyDown = (e) => {
      const mod = e.metaKey || e.ctrlKey;
      const target = e.target;
      const isInput =
        target &&
        (target.tagName === "INPUT" ||
          target.tagName === "TEXTAREA" ||
          target.isContentEditable);

      if (mod && e.key.toLowerCase() === "k") {
        e.preventDefault();
        onCommandPalette?.();
      } else if (mod && e.key.toLowerCase() === "b") {
        e.preventDefault();
        onToggleSidebar?.();
      } else if (mod && e.key.toLowerCase() === "j") {
        e.preventDefault();
        onToggleTerminal?.();
      } else if (e.key === "Escape") {
        onStopRun?.();
      } else if (e.key === "?" && !isInput && !mod) {
        e.preventDefault();
        onShowHelp?.();
      }
    };

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [onCommandPalette, onToggleSidebar, onToggleTerminal, onStopRun, onShowHelp]);
}

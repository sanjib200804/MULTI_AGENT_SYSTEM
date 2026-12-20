export function registerChatShortcuts({ onCommandPalette, onStop }) {
  const handler = (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      onCommandPalette?.();
    } else if (e.key === "Escape") {
      onStop?.();
    }
  };
  window.addEventListener("keydown", handler);
  return () => window.removeEventListener("keydown", handler);
}

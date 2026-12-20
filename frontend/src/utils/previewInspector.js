export const INSPECTOR_SCRIPT = `
<script>
(function() {
  document.addEventListener('click', function(e) {
    if (!window.__agentraInspect) return;
    e.preventDefault();
    e.stopPropagation();
    var el = e.target;
    window.parent.postMessage({
      type: 'agentra.element_selected',
      payload: {
        tag: el.tagName.toLowerCase(),
        id: el.id || '',
        className: typeof el.className === 'string' ? el.className : '',
        text: (el.innerText || '').trim().slice(0, 120),
        sourceFile: el.getAttribute('data-source') || ''
      }
    }, '*');
  }, true);
})();
</script>
`;

export function formatElementEditPrompt(selection, instruction) {
  if (!selection) return instruction;
  const target = [
    `<${selection.tag}>`,
    selection.id ? `#${selection.id}` : "",
    selection.sourceFile ? `(${selection.sourceFile})` : "",
  ]
    .filter(Boolean)
    .join(" ");
  return `[Selected element: ${target} | text="${selection.text || ""}"]\n${instruction}`;
}

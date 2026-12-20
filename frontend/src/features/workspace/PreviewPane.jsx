import React, { useState } from "react";
import { RefreshCw, ExternalLink, MousePointerClick, Monitor, Tablet, Smartphone } from "lucide-react";
import { Button, IconButton, Input, EmptyState } from "../../components/ui";
import { buildClickToEditPayload } from "./previewInspector";

const VIEWPORTS = {
  desktop: "w-full",
  tablet: "w-[768px] max-w-full",
  mobile: "w-[375px] max-w-full",
};

export default function PreviewPane({ src, srcDoc, onClickToEdit }) {
  const [viewport, setViewport] = useState("desktop");
  const [reloadKey, setReloadKey] = useState(0);
  const [inspecting, setInspecting] = useState(false);
  const [selectedSelector, setSelectedSelector] = useState("");
  const [editPrompt, setEditPrompt] = useState("");

  if (!src && !srcDoc) {
    return (
      <div className="flex h-full items-center justify-center">
        <EmptyState title="No preview available" description="Run or build a web app to preview it here." />
      </div>
    );
  }

  const handleSendEdit = (e) => {
    e.preventDefault();
    if (!editPrompt.trim()) return;
    onClickToEdit?.(
      buildClickToEditPayload({
        selector: selectedSelector || "body",
        prompt: editPrompt,
      })
    );
    setEditPrompt("");
    setInspecting(false);
  };

  return (
    <div className="flex h-full flex-col bg-[var(--bg-canvas)]">
      <div className="flex items-center justify-between border-b border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3 py-1.5">
        <div className="flex items-center gap-1">
          <IconButton label="Desktop view" size="sm" onClick={() => setViewport("desktop")}>
            <Monitor className="h-3.5 w-3.5" />
          </IconButton>
          <IconButton label="Tablet view" size="sm" onClick={() => setViewport("tablet")}>
            <Tablet className="h-3.5 w-3.5" />
          </IconButton>
          <IconButton label="Mobile view" size="sm" onClick={() => setViewport("mobile")}>
            <Smartphone className="h-3.5 w-3.5" />
          </IconButton>
        </div>

        <div className="flex items-center gap-1">
          <Button
            size="sm"
            variant={inspecting ? "primary" : "ghost"}
            onClick={() => setInspecting((v) => !v)}
          >
            <MousePointerClick className="h-3.5 w-3.5" />
            <span>Inspect</span>
          </Button>
          <IconButton label="Reload preview" size="sm" onClick={() => setReloadKey((k) => k + 1)}>
            <RefreshCw className="h-3.5 w-3.5" />
          </IconButton>
          {src && (
            <IconButton
              label="Open in new tab"
              size="sm"
              onClick={() => window.open(src, "_blank", "noopener,noreferrer")}
            >
              <ExternalLink className="h-3.5 w-3.5" />
            </IconButton>
          )}
        </div>
      </div>

      {inspecting && (
        <form
          onSubmit={handleSendEdit}
          className="flex items-center gap-2 border-b border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2"
        >
          <Input
            value={selectedSelector}
            onChange={(e) => setSelectedSelector(e.target.value)}
            placeholder="CSS selector (e.g. .hero-title)"
            aria-label="Target selector"
            className="w-44 font-mono"
          />
          <Input
            value={editPrompt}
            onChange={(e) => setEditPrompt(e.target.value)}
            placeholder="Describe visual edit..."
            aria-label="Click-to-edit prompt"
          />
          <Button type="submit" size="sm">
            Apply
          </Button>
        </form>
      )}

      <div className="flex flex-1 justify-center overflow-auto p-2">
        <iframe
          key={reloadKey}
          title="Live Preview"
          src={src}
          srcDoc={srcDoc}
          sandbox="allow-scripts allow-forms"
          className={`h-full rounded border border-[var(--border-default)] bg-white ${VIEWPORTS[viewport]}`}
        />
      </div>
    </div>
  );
}

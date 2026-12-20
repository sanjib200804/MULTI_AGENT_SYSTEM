/* eslint-disable react-hooks/purity */
import React, { useState, useEffect, useRef } from "react";
import { useAuthContext } from "../context/AuthContext";
import { useNavigate } from "react-router-dom";
import Sidebar from "../components/Sidebar";
import api from "../utils/axiosIntences";
import { Sparkles, Menu, PanelLeft } from "lucide-react";
import MessageList from "../components/chat/MessageList";
import ChatInputDock from "../components/chat/ChatInputDock";
import ArtifactPane from "../components/chat/ArtifactPane";
import { streamAgent } from "../utils/agentStream";
import { useAppStore } from "../stores/useAppStore";

const NODE_STATUS_LABELS = {
    router: "Routing request...",
    chat: "Thinking...",
    search: "Searching the web...",
    coding: "Writing code...",
    pdf: "Generating PDF...",
    pdfRag: "Reading PDF context...",
    ppt: "Building presentation...",
    vision: "Generating image...",
    imageAnalyzer: "Analyzing image...",
    website: "Building web app...",
    context_builder: "Loading context...",
    model: "Thinking...",
    tools: "Running tool...",
    write_file: "Writing file...",
    edit_file: "Editing file...",
    read_file: "Reading file...",
    search_code: "Searching code...",
    list_files: "Listing files...",
    run_command: "Running command...",
    web_search: "Searching the web...",
    create_artifact: "Creating artifact...",
};

export default function Chat() {
    const { user, loading, logout, setIsAuthModalOpen, refetchUser } = useAuthContext();
    const navigate = useNavigate();

    const {
        sidebarOpen,
        setSidebarOpen,
        rightPaneOpen: isPaneOpen,
        setRightPaneOpen: setIsPaneOpen,
        activeConversationId,
        setActiveConversationId,
    } = useAppStore();
    const [inputMessage, setInputMessage] = useState("");
    const [isThinking, setIsThinking] = useState(false);
    const [thinkingLabel, setThinkingLabel] = useState("Thinking...");
    const [copiedId, setCopiedId] = useState(null);
    const [paneArtifacts, setPaneArtifacts] = useState([]);
    const [activeArtifactIdx, setActiveArtifactIdx] = useState(0);
    const [lastRunInfo, setLastRunInfo] = useState(null);
    const abortControllerRef = useRef(null);

    // Dynamic Backend State
    const [conversations, setConversations] = useState([]);
    const [messages, setMessages] = useState([]);
    const [selectedAgent, setSelectedAgent] = useState("auto");
    const [selectedFile, setSelectedFile] = useState(null);

    const getPlaceholderText = () => {
        if (selectedFile) return `Instructions for "${selectedFile.name}"…`;
        switch (selectedAgent) {
            case "image":         return "E.g., A futuristic cyberpunk city, or attach an image to analyze…";
            case "pdfRag":        return "Attach a PDF file, then ask questions about its content…";
            case "ppt":           return "E.g., Create a 5-slide presentation on quantum computing…";
            case "coding":        return "E.g., Write a Python function to parse CSV files with error handling…";
            case "search":        return "E.g., What are the latest SpaceX Starbase updates?";
            case "website":       return "E.g., Build a sleek dark-themed designer portfolio website…";
            default:              return "Message Agentra multi-agent suite…";
        }
    };

    const messagesEndRef = useRef(null);
    const scrollContainerRef = useRef(null);
    const shouldAutoScrollRef = useRef(true);
    const fileInputRef   = useRef(null);
    const textareaRef    = useRef(null);

    // Auto-grow textarea
    useEffect(() => {
        const el = textareaRef.current;
        if (!el) return;
        el.style.height = "auto";
        el.style.height = Math.min(el.scrollHeight, 200) + "px";
    }, [inputMessage]);

    // Scroll to latest message (and keep pinned while TextType / artifacts grow)
    const scrollToBottom = (behavior = "auto") => {
        const el = scrollContainerRef.current;
        if (!el) return;
        if (behavior === "smooth") {
            el.scrollTo({ top: el.scrollHeight, behavior: "smooth" });
        } else {
            el.scrollTop = el.scrollHeight;
        }
    };

    useEffect(() => {
        if (shouldAutoScrollRef.current) {
            scrollToBottom("smooth");
        }
    }, [messages, isThinking]);

    // Observe content height changes (e.g. TextType typing out, images, artifacts)
    useEffect(() => {
        const container = scrollContainerRef.current;
        if (!container || typeof ResizeObserver === "undefined") return;

        const contentEl = container.firstElementChild;
        if (!contentEl) return;

        const observer = new ResizeObserver(() => {
            if (shouldAutoScrollRef.current) {
                scrollToBottom("auto");
            }
        });
        observer.observe(contentEl);
        return () => observer.disconnect();
    }, [activeConversationId, messages.length]);

    const handleScroll = () => {
        const el = scrollContainerRef.current;
        if (!el) return;
        const distanceFromBottom = el.scrollHeight - el.scrollTop - el.clientHeight;
        shouldAutoScrollRef.current = distanceFromBottom < 120;
    };

    // Protected Route Verification
    useEffect(() => {
        if (!loading && !user) {
            navigate("/");
            setIsAuthModalOpen(true);
        }
    }, [user, loading, navigate, setIsAuthModalOpen]);

    // Fetch conversations (only when logged-in user ID changes, not on credit refetch)
    const userId = user?.id;
    useEffect(() => {
        if (!userId) return;
        const fetchConversations = async () => {
            try {
                const response = await api.get("/api/chat/conversations");
                const data = Array.isArray(response.data) ? response.data : [];
                setConversations(data);
                setActiveConversationId((prev) =>
                    prev && data.some((c) => c.id === prev)
                        ? prev
                        : data.length > 0
                        ? data[0].id
                        : null
                );
            } catch (error) {
                console.error("Error fetching conversations:", error);
            }
        };
        fetchConversations();
    }, [userId]);

    // Fetch messages when conversation changes
    useEffect(() => {
        if (!activeConversationId) return;
        shouldAutoScrollRef.current = true;
        const fetchMessages = async () => {
            try {
                const response = await api.get(`/api/chat/conversations/${activeConversationId}/messages`);
                setMessages(response.data);
            } catch (error) {
                console.error("Error fetching messages:", error);
            }
        };
        fetchMessages();
    }, [activeConversationId]);

    if (loading) {
        return (
            <div className="flex h-screen w-screen items-center justify-center bg-slate-50 dark:bg-black text-slate-900 dark:text-white">
                <div className="flex flex-col items-center gap-4">
                    <div className="relative flex size-12 items-center justify-center rounded-2xl bg-black/[0.04] dark:bg-white/[0.06] border border-slate-200 dark:border-white/20 shadow-sm dark:shadow-[0_0_25px_rgba(255,255,255,0.1)]">
                        <Sparkles size={22} className="animate-spin text-slate-900 dark:text-white" />
                    </div>
                    <p className="text-xs font-semibold text-slate-500 dark:text-zinc-400 tracking-widest uppercase animate-pulse">
                        Initializing Agentra AI…
                    </p>
                </div>
            </div>
        );
    }

    if (!user) return null;

    // Handlers
    const handleNewChat = async () => {
        try {
            const response = await api.post("/api/chat/conversations", { title: "New Conversation" });
            const newConv = response.data;
            setConversations(prev => [newConv, ...prev]);
            setActiveConversationId(newConv.id);
            setMessages([]);
            if (window.innerWidth < 768) {
                setSidebarOpen(false);
            }
        } catch (error) {
            console.error("Error creating conversation:", error);
        }
    };

    const handleDeleteConversation = async (id) => {
        try {
            await api.delete(`/api/chat/conversations/${id}`);
            setConversations(prev => prev.filter(c => c.id !== id));
            if (activeConversationId === id) {
                const remaining = conversations.filter(c => c.id !== id);
                if (remaining.length > 0) {
                    setActiveConversationId(remaining[0].id);
                } else {
                    setActiveConversationId(null);
                    setMessages([]);
                }
            }
        } catch (error) {
            console.error("Error deleting conversation:", error);
        }
    };

    const handleCopy = (id, text) => {
        navigator.clipboard.writeText(text);
        setCopiedId(id);
        setTimeout(() => setCopiedId(null), 2000);
    };

    const handleEditMessage = async (msg, newContent) => {
        const idx = messages.findIndex((m) => m.id === msg.id);
        if (idx >= 0) {
            setMessages((prev) => prev.slice(0, idx));
        }
        try {
            if (msg.id && String(msg.id).includes("-")) {
                await api.patch(`/api/chat/messages/${msg.id}`, {
                    content: newContent,
                    truncate_after: true,
                });
            }
        } catch (err) {
            console.warn("Could not persist edited message truncation:", err);
        }
        handleSendMessage(newContent);
    };

    const handleRegenerate = (assistantIdx) => {
        for (let i = assistantIdx - 1; i >= 0; i--) {
            const candidate = messages[i];
            if (candidate && (candidate.role === "user" || candidate.sender === "user")) {
                const promptText = candidate.content || candidate.text || "";
                if (!promptText) return;
                setMessages((prev) => prev.slice(0, i));
                handleSendMessage(promptText);
                return;
            }
        }
    };

    const handleOpenArtifactPane = (artifact) => {
        if (!artifact) return;
        setPaneArtifacts((prev) => {
            const existing = prev.findIndex((a) => a.id && a.id === artifact.id);
            if (existing >= 0) {
                setActiveArtifactIdx(existing);
                return prev;
            }
            const next = [...prev, artifact];
            setActiveArtifactIdx(next.length - 1);
            return next;
        });
        setIsPaneOpen(true);
    };

    const handleApprovalDecision = async (messageId, approval, decision) => {
        setMessages((prev) =>
            prev.map((m) => (m.id === messageId ? { ...m, pendingApproval: null } : m))
        );
        if (!approval?.run_id) return;
        try {
            await api.post(`/api/agent/runs/${approval.run_id}/approve`, {
                call_id: approval.call_id,
                decision,
                tool_name: approval.name,
            });
        } catch (err) {
            console.error("Failed to submit approval decision:", err);
        }
    };

    const handleFileChange = (e) => {
        if (e.target.files && e.target.files.length > 0) {
            setSelectedFile(e.target.files[0]);
        }
    };

    const handleStop = () => {
        if (abortControllerRef.current) {
            abortControllerRef.current.abort();
            abortControllerRef.current = null;
        }
        setIsThinking(false);
        setThinkingLabel("Thinking...");
        setMessages((prev) =>
            prev.map((m) => (m.streaming ? { ...m, streaming: false } : m))
        );
    };

    const handleSendMessage = async (textToSend = inputMessage) => {
        const trimmed = textToSend.trim();
        if (!trimmed && !selectedFile) return;

        if (abortControllerRef.current) {
            abortControllerRef.current.abort();
        }
        const controller = new AbortController();
        abortControllerRef.current = controller;

        setInputMessage("");
        setIsThinking(true);
        setThinkingLabel("Thinking...");

        let currentConvId = activeConversationId;

        if (!currentConvId) {
            try {
                const titleText = trimmed.length > 30 ? `${trimmed.slice(0, 27)}…` : (trimmed || "New Conversation");
                const response = await api.post("/api/chat/conversations", { title: titleText });
                const newConv = response.data;
                setConversations(prev => [newConv, ...prev]);
                setActiveConversationId(newConv.id);
                currentConvId = newConv.id;
            } catch (error) {
                console.error("Error auto-creating conversation:", error);
                setIsThinking(false);
                abortControllerRef.current = null;
                return;
            }
        } else {
            const activeConv = conversations.find(c => c.id === currentConvId);
            if (activeConv && ["New Conversation", "Document Chat", "Untitled Conversation"].includes(activeConv.title)) {
                const newTitle = trimmed.length > 30 ? `${trimmed.slice(0, 27)}…` : trimmed;
                api.patch(`/api/chat/conversations/${currentConvId}`, { title: newTitle })
                    .then(() => setConversations(prev => prev.map(c => c.id === currentConvId ? { ...c, title: newTitle } : c)))
                    .catch(err => console.error("Error renaming conversation:", err));
            }
        }

        const tempMsgId = Date.now().toString();
        const assistantMsgId = (Date.now() + 1).toString();
        shouldAutoScrollRef.current = true;
        setMessages(prev => [...prev, {
            id: tempMsgId, role: "user", content: trimmed, created_at: new Date().toISOString()
        }]);

        const fileToSend = selectedFile;
        setSelectedFile(null);
        if (fileInputRef.current) fileInputRef.current.value = "";

        try {
            const formData = new FormData();
            formData.append("prompt", trimmed || `Analyze uploaded file: ${fileToSend?.name}`);
            formData.append("conversation_id", currentConvId);
            formData.append("agent_name", selectedAgent);
            if (fileToSend) formData.append("file", fileToSend);

            let assistantCreated = false;
            const ensureAssistantMessage = () => {
                if (assistantCreated) return;
                assistantCreated = true;
                setIsThinking(false);
                setMessages(prev => [...prev, {
                    id: assistantMsgId,
                    role: "assistant",
                    content: "",
                    images: [],
                    artifacts: [],
                    toolCalls: [],
                    streaming: true,
                    created_at: new Date().toISOString(),
                }]);
            };

            const INTERNAL_GRAPH_NODES = new Set(["router", "context_builder", "model", "tools", "extract_artifacts", "chat"]);

            await streamAgent({
                formData,
                signal: controller.signal,
                onToolCall: (evt) => {
                    if (NODE_STATUS_LABELS[evt.name]) {
                        setThinkingLabel(NODE_STATUS_LABELS[evt.name]);
                    }
                    if (!INTERNAL_GRAPH_NODES.has(evt.name)) {
                        ensureAssistantMessage();
                        setMessages(prev =>
                            prev.map(m =>
                                m.id === assistantMsgId
                                    ? {
                                          ...m,
                                          toolCalls: [
                                              ...(m.toolCalls || []),
                                              {
                                                  call_id: evt.call_id,
                                                  name: evt.name,
                                                  args: evt.args || {},
                                                  risk: evt.risk || "safe",
                                                  status: "running",
                                              },
                                          ],
                                      }
                                    : m
                            )
                        );
                    }
                },
                onToolResult: (evt) => {
                    if (INTERNAL_GRAPH_NODES.has(evt.name)) return;
                    setMessages(prev =>
                        prev.map(m =>
                            m.id === assistantMsgId
                                ? {
                                      ...m,
                                      toolCalls: (m.toolCalls || []).map(tc =>
                                          tc.call_id === evt.call_id
                                              ? {
                                                    ...tc,
                                                    status: evt.ok ? "ok" : "error",
                                                    duration_ms: evt.duration_ms,
                                                    preview: evt.preview,
                                                }
                                              : tc
                                      ),
                                  }
                                : m
                        )
                    );
                },
                onToken: (delta) => {
                    ensureAssistantMessage();
                    setMessages(prev =>
                        prev.map(m =>
                            m.id === assistantMsgId
                                ? { ...m, content: (m.content || "") + delta }
                                : m
                        )
                    );
                },
                onArtifact: (evt) => {
                    ensureAssistantMessage();
                    if (!evt.artifact) return;
                    setMessages(prev =>
                        prev.map(m =>
                            m.id === assistantMsgId
                                ? { ...m, artifacts: [...(m.artifacts || []), evt.artifact] }
                                : m
                        )
                    );
                    handleOpenArtifactPane(evt.artifact);
                },
                onCompleted: (evt) => {
                    ensureAssistantMessage();
                    setLastRunInfo({
                        agent: evt.agent,
                        latency_ms: evt.latency_ms,
                    });
                    setMessages(prev =>
                        prev.map(m =>
                            m.id === assistantMsgId
                                ? {
                                      ...m,
                                      streaming: false,
                                      images: evt.images?.length ? evt.images : m.images,
                                      artifacts: evt.artifacts?.length ? evt.artifacts : m.artifacts,
                                  }
                                : m
                        )
                    );
                    refetchUser();
                },
                onError: (evt) => {
                    ensureAssistantMessage();
                    setMessages(prev =>
                        prev.map(m =>
                            m.id === assistantMsgId
                                ? {
                                      ...m,
                                      streaming: false,
                                      content: m.content
                                          ? `${m.content}\n\n${evt.message || "Stream interrupted."}`
                                          : (evt.message || "Sorry, Agentra encountered an error."),
                                  }
                                : m
                        )
                    );
                },
            });
        } catch (error) {
            if (error?.name === "AbortError") {
                return;
            }
            console.error("Agent stream error:", error);
            setMessages(prev => [...prev, {
                id: assistantMsgId,
                role: "assistant",
                content: "Sorry, Agentra encountered an error processing your request. Please try again.",
                created_at: new Date().toISOString(),
            }]);
        } finally {
            if (abortControllerRef.current === controller) {
                abortControllerRef.current = null;
            }
            setIsThinking(false);
            setThinkingLabel("Thinking...");
            setMessages(prev =>
                prev.map(m => (m.id === assistantMsgId ? { ...m, streaming: false } : m))
            );
        }
    };

    const handleKeyPress = (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    };

    const userInitials = (user.fullname || user.displayName || "U").slice(0, 1).toUpperCase();

    return (
        <div className="flex h-screen w-screen bg-slate-50 dark:bg-black bg-diamond-mesh text-slate-900 dark:text-zinc-100 font-sans overflow-hidden selection:bg-slate-900/15 dark:selection:bg-white/20">

            {/* Sidebar component */}
            <Sidebar
                sidebarOpen={sidebarOpen}
                setSidebarOpen={setSidebarOpen}
                conversations={conversations}
                activeConversationId={activeConversationId}
                setActiveConversationId={setActiveConversationId}
                handleNewChat={handleNewChat}
                handleDeleteConversation={handleDeleteConversation}
                user={user}
                logout={logout}
                lastRunInfo={lastRunInfo}
            />

            {/* MAIN CONTENT AREA */}
            <main className="relative flex flex-1 flex-col h-full overflow-hidden bg-slate-50 dark:bg-black transition-colors duration-200">

                {/* Subtle Ambient Monochrome lighting in viewport */}
                <div className="absolute inset-0 pointer-events-none overflow-hidden" aria-hidden="true">
                    <div className="absolute top-8 left-1/2 -translate-x-1/2 w-[750px] h-[360px] bg-slate-900/[0.03] dark:bg-white/[0.02] blur-[140px] pointer-events-none rounded-full" />
                    <div className="absolute bottom-28 right-12 w-[450px] h-[300px] bg-slate-900/[0.02] dark:bg-white/[0.015] blur-[120px] pointer-events-none rounded-full" />
                </div>

                {/* Floating sidebar open button (visible whenever sidebar is hidden) */}
                {!sidebarOpen && (
                    <button
                        onClick={() => setSidebarOpen(true)}
                        className="fixed top-4 left-4 z-30 p-2 rounded-xl bg-white/90 dark:bg-zinc-950/90 border border-slate-200 dark:border-white/20 text-slate-600 dark:text-zinc-300 hover:text-black dark:hover:text-white hover:border-slate-400 dark:hover:border-white/40 shadow-md backdrop-blur-md transition cursor-pointer"
                        title="Open Sidebar"
                    >
                        <PanelLeft size={18} />
                    </button>
                )}

                {/* Message Viewport */}
                <div
                    ref={scrollContainerRef}
                    onScroll={handleScroll}
                    className="flex-1 overflow-y-auto custom-scrollbar"
                >
                    {messages.length > 0 && (
                        <MessageList
                            messages={messages}
                            isThinking={isThinking}
                            thinkingLabel={thinkingLabel}
                            copiedId={copiedId}
                            handleCopy={handleCopy}
                            onEditMessage={handleEditMessage}
                            onRegenerate={handleRegenerate}
                            onApprovalDecision={handleApprovalDecision}
                            onOpenArtifactPane={handleOpenArtifactPane}
                            messagesEndRef={messagesEndRef}
                        />
                    )}
                </div>

                {/* Floating Input Dock */}
                <ChatInputDock
                    inputMessage={inputMessage}
                    setInputMessage={setInputMessage}
                    selectedAgent={selectedAgent}
                    setSelectedAgent={setSelectedAgent}
                    selectedFile={selectedFile}
                    setSelectedFile={setSelectedFile}
                    handleFileChange={handleFileChange}
                    handleSendMessage={handleSendMessage}
                    handleKeyPress={handleKeyPress}
                    getPlaceholderText={getPlaceholderText}
                    fileInputRef={fileInputRef}
                    textareaRef={textareaRef}
                    isStreaming={isThinking || messages.some((m) => m.streaming)}
                    onStop={handleStop}
                />

            </main>

            {isPaneOpen && paneArtifacts.length > 0 && (
                <ArtifactPane
                    artifacts={paneArtifacts}
                    activeIndex={activeArtifactIdx}
                    onSelectIndex={setActiveArtifactIdx}
                    onClose={() => setIsPaneOpen(false)}
                />
            )}
        </div>
    );
}
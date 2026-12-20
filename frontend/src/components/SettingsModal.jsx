import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  X,
  User,
  Palette,
  Puzzle,
  Code2,
  Sparkles,
  Sun,
  Moon,
  Monitor,
  Cpu,
} from "lucide-react";

const TABS = [
  { id: "account", label: "Account", icon: User },
  { id: "appearance", label: "Appearance", icon: Palette },
  { id: "models", label: "Models", icon: Cpu },
  { id: "plugins", label: "Plugins", icon: Puzzle },
  { id: "code", label: "Code", icon: Code2 },
  { id: "skills", label: "Skills", icon: Sparkles },
];

export default function SettingsModal({ isOpen, onClose, user, lastRunInfo }) {
  const [activeTab, setActiveTab] = useState("account");
  const [theme, setTheme] = useState(() => localStorage.getItem("theme") || "system");
  const [interfaceFont, setInterfaceFont] = useState(
    () => localStorage.getItem("interfaceFont") || "system"
  );
  const [responseFont, setResponseFont] = useState(
    () => localStorage.getItem("responseFont") || "default"
  );
  const [transcriptWidth, setTranscriptWidth] = useState(
    () => localStorage.getItem("transcriptWidth") || "default"
  );

  const userInitials = (user?.fullname || user?.displayName || user?.name || "U")
    .slice(0, 1)
    .toUpperCase();
  const fullName = user?.fullname || user?.displayName || user?.name || "User";

  const handleThemeChange = (nextTheme) => {
    setTheme(nextTheme);
    localStorage.setItem("theme", nextTheme);
    const root = document.documentElement;
    if (nextTheme === "dark") {
      root.classList.add("dark");
    } else if (nextTheme === "light") {
      root.classList.remove("dark");
    } else {
      const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
      root.classList.toggle("dark", prefersDark);
    }
  };

  const handleSettingChange = (key, setter, value) => {
    setter(value);
    localStorage.setItem(key, value);
    const root = document.documentElement;
    if (key === "interfaceFont") {
      const fontMap = {
        system: "system-ui, -apple-system, sans-serif",
        inter: "'Inter', sans-serif",
        geist: "'Geist', sans-serif",
        mono: "ui-monospace, SFMono-Regular, monospace",
      };
      root.style.setProperty("--interface-font", fontMap[value] || fontMap.system);
    } else if (key === "responseFont") {
      const fontMap = {
        default: "inherit",
        sans: "ui-sans-serif, system-ui, sans-serif",
        serif: "ui-serif, Georgia, serif",
        mono: "ui-monospace, SFMono-Regular, monospace",
      };
      root.style.setProperty("--response-font", fontMap[value] || fontMap.default);
    } else if (key === "transcriptWidth") {
      const widthMap = {
        compact: "42rem",
        default: "48rem",
        wide: "64rem",
        full: "100%",
      };
      root.style.setProperty("--transcript-max-width", widthMap[value] || widthMap.default);
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={onClose}
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4"
        >
          <motion.div
            initial={{ opacity: 0, scale: 0.96, y: 8 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.96, y: 8 }}
            transition={{ duration: 0.16 }}
            onClick={(e) => e.stopPropagation()}
            className="w-full max-w-3xl h-[540px] max-h-[85vh] rounded-2xl border border-slate-200 dark:border-white/10 bg-white dark:bg-zinc-900 shadow-2xl flex overflow-hidden"
          >
            {/* Left Sidebar */}
            <aside className="w-52 shrink-0 border-r border-slate-200 dark:border-white/[0.08] bg-slate-50 dark:bg-zinc-950 p-3 flex flex-col">
              <div className="px-2.5 py-2 mb-2">
                <h2 className="text-sm font-semibold text-slate-900 dark:text-white">
                  Settings
                </h2>
              </div>
              <nav className="space-y-1 flex-1">
                {TABS.map((tab) => {
                  const Icon = tab.icon;
                  const active = activeTab === tab.id;
                  return (
                    <button
                      key={tab.id}
                      type="button"
                      onClick={() => setActiveTab(tab.id)}
                      className={`w-full flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-xs font-medium transition cursor-pointer ${
                        active
                          ? "bg-slate-200/80 dark:bg-white/10 text-slate-900 dark:text-white"
                          : "text-slate-600 dark:text-zinc-400 hover:bg-slate-200/50 dark:hover:bg-white/5 hover:text-slate-900 dark:hover:text-white"
                      }`}
                    >
                      <Icon size={15} />
                      {tab.label}
                    </button>
                  );
                })}
              </nav>
            </aside>

            {/* Right Content */}
            <div className="flex-1 flex flex-col min-w-0">
              <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 dark:border-white/[0.08]">
                <h3 className="text-sm font-semibold text-slate-900 dark:text-white capitalize">
                  {activeTab}
                </h3>
                <button
                  type="button"
                  onClick={onClose}
                  className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/10 transition cursor-pointer"
                  aria-label="Close settings"
                >
                  <X size={16} />
                </button>
              </div>

              <div className="flex-1 overflow-y-auto p-6 space-y-6">
                {activeTab === "account" && (
                  <div className="space-y-6">
                    <div className="flex items-center gap-4">
                      {user?.avatar || user?.photoURL ? (
                        <img
                          src={user.avatar || user.photoURL}
                          referrerPolicy="no-referrer"
                          alt="Profile"
                          className="size-16 rounded-2xl object-cover border border-slate-200 dark:border-white/10"
                        />
                      ) : (
                        <div className="flex size-16 items-center justify-center rounded-2xl bg-slate-200 dark:bg-zinc-800 border border-slate-300 dark:border-white/15 text-xl font-bold text-slate-800 dark:text-white">
                          {userInitials}
                        </div>
                      )}
                      <div>
                        <p className="text-xs font-medium text-slate-500 dark:text-zinc-400">
                          Profile Photo
                        </p>
                        <p className="text-sm font-semibold text-slate-900 dark:text-white mt-0.5">
                          {fullName}
                        </p>
                        <p className="text-xs text-slate-500 dark:text-zinc-400">
                          {user?.email || "No email"}
                        </p>
                      </div>
                    </div>

                    <div className="space-y-2">
                      <label className="block text-xs font-medium text-slate-700 dark:text-zinc-300">
                        Full name
                      </label>
                      <input
                        type="text"
                        readOnly
                        value={fullName}
                        className="w-full max-w-sm rounded-lg border border-slate-200 dark:border-white/10 bg-slate-50 dark:bg-zinc-950 px-3 py-2 text-xs text-slate-900 dark:text-white focus:outline-none"
                      />
                    </div>
                  </div>
                )}

                {activeTab === "appearance" && (
                  <div className="space-y-6">
                    <div>
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 dark:text-zinc-500 mb-3">
                        General
                      </h4>
                      <div className="space-y-4">
                        <div className="flex items-center justify-between gap-4">
                          <div>
                            <p className="text-xs font-medium text-slate-900 dark:text-white">
                              Theme
                            </p>
                            <p className="text-[11px] text-slate-500 dark:text-zinc-400">
                              Choose your preferred color mode
                            </p>
                          </div>
                          <div className="flex items-center gap-1 rounded-lg border border-slate-200 dark:border-white/10 p-1 bg-slate-50 dark:bg-zinc-950">
                            {[
                              { id: "light", label: "Light", icon: Sun },
                              { id: "dark", label: "Dark", icon: Moon },
                              { id: "system", label: "System", icon: Monitor },
                            ].map((opt) => {
                              const Icon = opt.icon;
                              return (
                                <button
                                  key={opt.id}
                                  type="button"
                                  onClick={() => handleThemeChange(opt.id)}
                                  className={`flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs font-medium transition cursor-pointer ${
                                    theme === opt.id
                                      ? "bg-white dark:bg-zinc-800 text-slate-900 dark:text-white shadow-sm"
                                      : "text-slate-500 dark:text-zinc-400 hover:text-slate-900 dark:hover:text-white"
                                  }`}
                                >
                                  <Icon size={13} />
                                  {opt.label}
                                </button>
                              );
                            })}
                          </div>
                        </div>

                        <div className="flex items-center justify-between gap-4">
                          <div>
                            <p className="text-xs font-medium text-slate-900 dark:text-white">
                              Interface font
                            </p>
                            <p className="text-[11px] text-slate-500 dark:text-zinc-400">
                              Font used for navigation and UI controls
                            </p>
                          </div>
                          <select
                            value={interfaceFont}
                            onChange={(e) =>
                              handleSettingChange("interfaceFont", setInterfaceFont, e.target.value)
                            }
                            className="rounded-lg border border-slate-200 dark:border-white/10 bg-slate-50 dark:bg-zinc-950 px-3 py-1.5 text-xs text-slate-900 dark:text-white focus:outline-none"
                          >
                            <option value="system">System Default</option>
                            <option value="inter">Inter</option>
                            <option value="geist">Geist</option>
                            <option value="mono">Monospace</option>
                          </select>
                        </div>

                        <div className="flex items-center justify-between gap-4">
                          <div>
                            <p className="text-xs font-medium text-slate-900 dark:text-white">
                              Response font
                            </p>
                            <p className="text-[11px] text-slate-500 dark:text-zinc-400">
                              Font used for assistant messages
                            </p>
                          </div>
                          <select
                            value={responseFont}
                            onChange={(e) =>
                              handleSettingChange("responseFont", setResponseFont, e.target.value)
                            }
                            className="rounded-lg border border-slate-200 dark:border-white/10 bg-slate-50 dark:bg-zinc-950 px-3 py-1.5 text-xs text-slate-900 dark:text-white focus:outline-none"
                          >
                            <option value="default">Default</option>
                            <option value="sans">Sans-serif</option>
                            <option value="serif">Serif</option>
                            <option value="mono">Monospace</option>
                          </select>
                        </div>

                        <div className="flex items-center justify-between gap-4">
                          <div>
                            <p className="text-xs font-medium text-slate-900 dark:text-white">
                              Transcript width
                            </p>
                            <p className="text-[11px] text-slate-500 dark:text-zinc-400">
                              Maximum width of the chat conversation area
                            </p>
                          </div>
                          <select
                            value={transcriptWidth}
                            onChange={(e) =>
                              handleSettingChange(
                                "transcriptWidth",
                                setTranscriptWidth,
                                e.target.value
                              )
                            }
                            className="rounded-lg border border-slate-200 dark:border-white/10 bg-slate-50 dark:bg-zinc-950 px-3 py-1.5 text-xs text-slate-900 dark:text-white focus:outline-none"
                          >
                            <option value="compact">Compact</option>
                            <option value="default">Default</option>
                            <option value="wide">Wide</option>
                            <option value="full">Full width</option>
                          </select>
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                {activeTab === "models" && (() => {
                  const tokenLimit = user?.token_limit ?? 10000;
                  const remainingTokens = user?.tokens ?? tokenLimit;
                  const usedTokens = Math.max(0, tokenLimit - remainingTokens);
                  const usedPercent = tokenLimit > 0
                    ? Math.min(100, Math.round((usedTokens / tokenLimit) * 100))
                    : 0;
                  const currentModel =
                    lastRunInfo?.model ||
                    user?.model ||
                    localStorage.getItem("selectedModel") ||
                    "auto";

                  return (
                    <div className="space-y-6">
                      <div className="rounded-xl border border-slate-200 dark:border-white/10 bg-slate-50 dark:bg-zinc-950 p-4 space-y-3">
                        <div className="flex items-center justify-between">
                          <span className="text-xs font-medium text-slate-600 dark:text-zinc-400">
                            Current model
                          </span>
                          <span className="px-2.5 py-1 rounded-md bg-white dark:bg-zinc-900 border border-slate-200 dark:border-white/10 text-xs font-mono font-semibold text-slate-900 dark:text-white">
                            {currentModel}
                          </span>
                        </div>

                        <div className="space-y-1.5 pt-2 border-t border-slate-200 dark:border-white/[0.08]">
                          <div className="flex items-center justify-between text-xs">
                            <span className="font-medium text-slate-700 dark:text-zinc-300">
                              Usage
                            </span>
                            <span className="font-semibold text-slate-900 dark:text-white">
                              {usedPercent}%
                            </span>
                          </div>
                          <div className="w-full h-2 rounded-full bg-slate-200 dark:bg-zinc-800 overflow-hidden">
                            <div
                              className="h-full rounded-full bg-indigo-500 transition-all duration-300"
                              style={{ width: `${usedPercent}%` }}
                            />
                          </div>
                        </div>
                      </div>
                    </div>
                  );
                })()}

                {activeTab === "plugins" && (
                  <div className="space-y-2">
                    <p className="text-xs text-slate-600 dark:text-zinc-400">
                      Manage connected plugins and MCP integrations.
                    </p>
                    <div className="rounded-xl border border-dashed border-slate-200 dark:border-white/10 p-6 text-center text-xs text-slate-500 dark:text-zinc-400">
                      No plugins configured yet.
                    </div>
                  </div>
                )}

                {activeTab === "code" && (
                  <div className="space-y-2">
                    <p className="text-xs text-slate-600 dark:text-zinc-400">
                      Configure code execution, sandbox, and editor preferences.
                    </p>
                    <div className="rounded-xl border border-dashed border-slate-200 dark:border-white/10 p-6 text-center text-xs text-slate-500 dark:text-zinc-400">
                      Code &amp; sandbox settings will appear here.
                    </div>
                  </div>
                )}

                {activeTab === "skills" && (
                  <div className="space-y-2">
                    <p className="text-xs text-slate-600 dark:text-zinc-400">
                      View and manage agent skills available in your workspace.
                    </p>
                    <div className="rounded-xl border border-dashed border-slate-200 dark:border-white/10 p-6 text-center text-xs text-slate-500 dark:text-zinc-400">
                      No custom skills enabled yet.
                    </div>
                  </div>
                )}
              </div>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}

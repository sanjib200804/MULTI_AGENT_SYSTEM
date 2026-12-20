import { create } from "zustand";

export const useAppStore = create((set) => ({
  sidebarOpen: typeof window !== "undefined" ? window.innerWidth >= 768 : true,
  rightPaneOpen: false,
  rightPaneTab: "preview",
  commandPaletteOpen: false,
  activeConversationId: null,
  activeRunId: null,
  planSteps: [],

  setSidebarOpen: (open) => set({ sidebarOpen: open }),
  toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
  setRightPaneOpen: (open) => set({ rightPaneOpen: open }),
  setRightPaneTab: (tab) => set({ rightPaneTab: tab, rightPaneOpen: true }),
  setCommandPaletteOpen: (open) => set({ commandPaletteOpen: open }),
  setActiveConversationId: (id) => set({ activeConversationId: id }),
  setActiveRunId: (id) => set({ activeRunId: id }),
  setPlanSteps: (planSteps) => set({ planSteps }),
}));

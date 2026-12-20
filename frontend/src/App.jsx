import React from "react";
import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import Home from "./pages/Home";
import Chat from "./pages/Chat";
import NavBar from "./components/NavBar";
import LenisScroll from "./components/LenisScroll";
import AuthModal from "./components/AuthModal";
import SnowfallBackground from "./components/SnowfallBackground";
import ErrorBoundary from "./components/ErrorBoundary";
import RequireAuth from "./components/RequireAuth";
import { EmptyState } from "./components/ui";

const MARKETING_PATHS = new Set(["/", "/features", "/pricing", "/contact"]);

function PlaceholderScreen({ title, description }) {
  return (
    <div className="flex h-screen w-full items-center justify-center bg-[var(--bg-canvas)] text-[var(--text-primary)]">
      <EmptyState title={title} description={description} />
    </div>
  );
}

const App = () => {
  const { pathname } = useLocation();
  const isMarketing = MARKETING_PATHS.has(pathname);

  return (
    <>
      {isMarketing && (
        <>
          <SnowfallBackground />
          <LenisScroll />
        </>
      )}
      <AuthModal />
      {isMarketing && <NavBar />}
      <ErrorBoundary>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/features" element={<Home />} />
          <Route path="/pricing" element={<Home />} />
          <Route path="/contact" element={<Home />} />

          <Route path="/dashboard" element={<Navigate to="/c/new" replace />} />

          <Route
            path="/p/:projectId"
            element={
              <RequireAuth>
                <Chat />
              </RequireAuth>
            }
          />
          <Route
            path="/c/:conversationId"
            element={
              <RequireAuth>
                <Chat />
              </RequireAuth>
            }
          />
          <Route
            path="/settings"
            element={
              <RequireAuth>
                <PlaceholderScreen
                  title="Settings"
                  description="Models, BYO keys, budgets, permissions, teams, and API keys (Milestone E1)."
                />
              </RequireAuth>
            }
          />
          <Route
            path="/marketplace"
            element={
              <RequireAuth>
                <PlaceholderScreen
                  title="Marketplace"
                  description="Discover, install, and manage Agentra plugins (Milestone E3)."
                />
              </RequireAuth>
            }
          />
          <Route
            path="/share/:id"
            element={
              <PlaceholderScreen
                title="Shared Session"
                description="Read-only shared run & fork view (Milestone E3)."
              />
            }
          />
        </Routes>
      </ErrorBoundary>
    </>
  );
};

export default App;

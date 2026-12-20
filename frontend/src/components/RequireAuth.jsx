import React, { useEffect } from "react";
import { Navigate, useLocation } from "react-router-dom";
import { useAuthContext } from "../context/AuthContext";
import { Skeleton } from "./ui";

export default function RequireAuth({ children }) {
  const { user, loading, setIsAuthModalOpen } = useAuthContext();
  const location = useLocation();

  useEffect(() => {
    if (!loading && !user) {
      setIsAuthModalOpen?.(true);
    }
  }, [loading, user, setIsAuthModalOpen]);

  if (loading) {
    return (
      <div className="flex h-screen w-full items-center justify-center bg-[var(--bg-canvas)] p-6">
        <div className="w-full max-w-md space-y-3">
          <Skeleton className="h-6 w-1/2" />
          <Skeleton className="h-24 w-full" />
        </div>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/" state={{ from: location }} replace />;
  }

  return children;
}

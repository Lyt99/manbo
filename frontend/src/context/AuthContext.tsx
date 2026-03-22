import React, { createContext, useContext, useEffect, useState } from "react";
import type { User } from "../types";
import { getMe, getSystemStatus, logout as apiLogout } from "../api/auth";

interface AuthContextValue {
  currentUser: User | null;
  setCurrentUser: (user: User | null) => void;
  setupRequired: boolean;
  setSetupRequired: (v: boolean) => void;
  logout: () => Promise<void>;
  loading: boolean;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [currentUser, setCurrentUserState] = useState<User | null>(null);
  const [setupRequired, setSetupRequired] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function init() {
      try {
        const status = await getSystemStatus();
        if (status.setup_required) {
          setSetupRequired(true);
          return;
        }
        const user = await getMe();
        setCurrentUserState(user);
      } catch {
        // Not authenticated — leave currentUser as null
      } finally {
        setLoading(false);
      }
    }
    init();
  }, []);

  function setCurrentUser(user: User | null) {
    setCurrentUserState(user);
  }

  async function logout() {
    try {
      await apiLogout();
    } finally {
      setCurrentUserState(null);
    }
  }

  return (
    <AuthContext.Provider value={{ currentUser, setCurrentUser, setupRequired, setSetupRequired, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}

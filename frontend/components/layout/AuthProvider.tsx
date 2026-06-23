"use client";

import { createContext, useContext, useEffect, useState } from "react";
import * as api from "@/lib/api";
import type { UserOut } from "@/lib/types";

interface AuthState {
  token: string | null;
  ready: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (payload: Parameters<typeof api.register>[0]) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [token, setTokenState] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    setTokenState(api.getToken());
    setReady(true);
  }, []);

  const login = async (email: string, password: string) => {
    const res = await api.login(email, password);
    api.setToken(res.access_token);
    setTokenState(res.access_token);
  };

  const register = async (payload: Parameters<typeof api.register>[0]) => {
    await api.register(payload);
    await login(payload.email, payload.password);
  };

  const logout = () => {
    api.clearToken();
    setTokenState(null);
  };

  return (
    <AuthContext.Provider value={{ token, ready, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}

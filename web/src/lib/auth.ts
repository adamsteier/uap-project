"use client";

import React, { createContext, useContext, useState, useEffect, useCallback } from "react";

interface AuthContextValue {
  apiKey: string | null;
  isAuthenticated: boolean;
  login: (key: string) => void;
  logout: () => void;
  isLoading: boolean;
}

const AuthContext = createContext<AuthContextValue>({
  apiKey: null,
  isAuthenticated: false,
  login: () => {},
  logout: () => {},
  isLoading: true,
});

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [apiKey, setApiKey] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const stored = localStorage.getItem("uap_api_key");
    if (stored) {
      setApiKey(stored);
    }
    setIsLoading(false);
  }, []);

  const login = useCallback((key: string) => {
    localStorage.setItem("uap_api_key", key);
    setApiKey(key);
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem("uap_api_key");
    setApiKey(null);
  }, []);

  return React.createElement(
    AuthContext.Provider,
    {
      value: {
        apiKey,
        isAuthenticated: !!apiKey,
        login,
        logout,
        isLoading,
      },
    },
    children
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}

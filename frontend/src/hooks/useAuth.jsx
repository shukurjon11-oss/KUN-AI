import { createContext, useCallback, useContext, useEffect, useState } from "react";

import { api, clearTokens, setTokens } from "../services/api";
import { getInitData } from "../services/telegram";

const AuthContext = createContext(null);

const ALLOW_DEV =
  String(import.meta.env.VITE_ALLOW_DEV_LOGIN ?? "true").toLowerCase() !== "false";

export function AuthProvider({ children }) {
  const [state, setState] = useState({
    loading: true,
    user: null,
    devMode: false,
    error: null,
  });

  const authenticate = useCallback(async () => {
    setState((prev) => ({ ...prev, loading: true, error: null }));
    const initData = getInitData();
    try {
      let data;
      if (initData) {
        data = await api("/accounts/auth/telegram/", {
          method: "POST",
          body: { init_data: initData },
        });
      } else if (ALLOW_DEV) {
        data = await api("/accounts/auth/dev-login/", { method: "POST", body: {} });
      } else {
        setState({
          loading: false,
          user: null,
          devMode: false,
          error: "Kun AI Telegram Mini App orqali ochiladi.",
        });
        return;
      }
      setTokens(data.access, data.refresh);
      setState({
        loading: false,
        user: data.user,
        devMode: Boolean(data.dev_mode),
        error: null,
      });
    } catch (error) {
      setState({
        loading: false,
        user: null,
        devMode: false,
        error: error.message || "Kirishda xatolik yuz berdi.",
      });
    }
  }, []);

  useEffect(() => {
    authenticate();
  }, [authenticate]);

  const refreshUser = useCallback(async () => {
    try {
      const me = await api("/accounts/me/");
      setState((prev) => ({ ...prev, user: me }));
      return me;
    } catch {
      return null;
    }
  }, []);

  const logout = useCallback(() => {
    clearTokens();
    setState({ loading: false, user: null, devMode: false, error: null });
  }, []);

  return (
    <AuthContext.Provider value={{ ...state, refreshUser, authenticate, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth AuthProvider ichida ishlatilishi kerak");
  return context;
}

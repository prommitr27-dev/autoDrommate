import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

import { ApiError, authApi, residentApi, setUnauthorizedHandler } from "../api/client";
import type { CurrentUser, TokenResponse } from "../api/types";
import { lineDiagnostic } from "../lineClient";

const tokenKey = "dormitory.admin.access-token";

interface AuthContextValue {
  token: string | null;
  user: CurrentUser | null;
  isLoading: boolean;
  passwordChangeRequired: boolean;
  login: (username: string, password: string) => Promise<void>;
  changePassword: (currentPassword: string, newPassword: string) => Promise<void>;
  logout: () => void;
  completeExternalLogin: (response: TokenResponse) => Promise<void>;
  lineIdToken: string | null;
  setLineIdToken: (token: string | null) => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

function storedToken() {
  return sessionStorage.getItem(tokenKey);
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(storedToken);
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [isLoading, setIsLoading] = useState(Boolean(storedToken()));
  const [passwordChangeRequired, setPasswordChangeRequired] = useState(false);
  const [lineIdToken, setLineIdToken] = useState<string | null>(null);

  const logout = useCallback(() => {
    sessionStorage.removeItem(tokenKey);
    setToken(null);
    setUser(null);
    setPasswordChangeRequired(false);
    setIsLoading(false);
  }, []);

  const loadUser = useCallback(async (accessToken: string) => {
    const currentUser = await authApi.me(accessToken);
    setUser(currentUser);
    setPasswordChangeRequired(false);
    return currentUser;
  }, []);

  useEffect(() => {
    setUnauthorizedHandler(logout);
    return () => setUnauthorizedHandler(undefined);
  }, [logout]);

  useEffect(() => {
    if (!token) return;
    void (async () => {
      try {
        await loadUser(token);
      } catch (error) {
        if (error instanceof ApiError && error.status === 403) setPasswordChangeRequired(true);
        else logout();
      } finally {
        setIsLoading(false);
      }
    })();
  }, [loadUser, logout, token]);

  const login = useCallback(async (username: string, password: string) => {
    const response = await authApi.login(username, password);
    sessionStorage.setItem(tokenKey, response.access_token);
    setToken(response.access_token);
    setIsLoading(false);
    if (response.must_change_password) {
      setPasswordChangeRequired(true);
      return;
    }
    const currentUser = await loadUser(response.access_token);
    if (lineIdToken && currentUser.role === "resident") {
      lineDiagnostic("attempting resident LINE link");
      await residentApi.linkLine(response.access_token, lineIdToken);
      await residentApi.me(response.access_token);
      setLineIdToken(null);
    }
  }, [lineIdToken, loadUser]);

  const completeExternalLogin = useCallback(async (response: TokenResponse) => {
    sessionStorage.setItem(tokenKey, response.access_token);
    setToken(response.access_token); setIsLoading(false);
    if (response.must_change_password) { setPasswordChangeRequired(true); return; }
    await loadUser(response.access_token);
  }, [loadUser]);

  const changePassword = useCallback(async (currentPassword: string, newPassword: string) => {
    if (!token) throw new ApiError(401, "Your session has expired. Please sign in again.");
    const response = await authApi.changePassword(token, currentPassword, newPassword);
    sessionStorage.setItem(tokenKey, response.access_token);
    setToken(response.access_token);
    const currentUser = await loadUser(response.access_token);
    if (lineIdToken && currentUser.role === "resident") {
      lineDiagnostic("attempting resident LINE link");
      await residentApi.linkLine(response.access_token, lineIdToken);
      await residentApi.me(response.access_token);
      setLineIdToken(null);
    }
  }, [lineIdToken, loadUser, token]);

  const value = useMemo(() => ({ token, user, isLoading, passwordChangeRequired, login, changePassword, logout, completeExternalLogin, lineIdToken, setLineIdToken }), [changePassword, completeExternalLogin, isLoading, lineIdToken, login, logout, passwordChangeRequired, token, user]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside AuthProvider");
  return context;
}

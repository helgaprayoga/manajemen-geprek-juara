import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";

import { ACCESS_KEY, api, REFRESH_KEY } from "@/lib/api";
import type { AuthUser, Me } from "@/lib/types";

interface AuthContextValue {
  user: AuthUser | null;
  me: Me | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

function userFromMe(me: Me): AuthUser {
  return {
    id: me.user_id ?? me.customer_id ?? 0,
    email: me.email ?? "",
    full_name: me.full_name ?? me.email ?? "Pengguna",
    roles: me.roles,
    permissions: me.permissions,
  };
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [me, setMe] = useState<Me | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    const access = localStorage.getItem(ACCESS_KEY);

    if (!access) {
      setLoading(false);
      return;
    }

    api
      .me()
      .then((data) => {
        if (!active) return;
        setMe(data);
        setUser(userFromMe(data));
      })
      .catch(() => {
        if (!active) return;
        localStorage.removeItem(ACCESS_KEY);
        localStorage.removeItem(REFRESH_KEY);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const tokens = await api.loginStaff(email, password);
    localStorage.setItem(ACCESS_KEY, tokens.access_token);
    localStorage.setItem(REFRESH_KEY, tokens.refresh_token);
    setUser(tokens.user);
    const profile = await api.me();
    setMe(profile);
    setUser(userFromMe(profile));
  }, []);

  const logout = useCallback(() => {
    api.logout();
    setUser(null);
    setMe(null);
  }, []);

  const value = useMemo(
    () => ({ user, me, loading, login, logout }),
    [user, me, loading, login, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth harus dipakai di dalam AuthProvider");
  }
  return context;
}

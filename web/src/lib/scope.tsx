import { useMemo, useState, type ReactNode } from "react";

export interface ScopeContextValue {
  branchId: string;
  setBranchId: (branchId: string) => void;
}

import { ScopeContext } from "@/lib/scope-context";
const STORAGE_KEY = "geprek.scope.branch";

export function ScopeProvider({ children }: { children: ReactNode }) {
  const [branchId, setBranchIdState] = useState(
    () => localStorage.getItem(STORAGE_KEY) ?? "all",
  );

  const value = useMemo(
    () => ({
      branchId,
      setBranchId: (next: string) => {
        localStorage.setItem(STORAGE_KEY, next);
        setBranchIdState(next);
      },
    }),
    [branchId],
  );

  return <ScopeContext.Provider value={value}>{children}</ScopeContext.Provider>;
}

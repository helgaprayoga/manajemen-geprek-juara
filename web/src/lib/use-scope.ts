import { useContext } from "react";

import { ScopeContext } from "@/lib/scope-context";

export function useScope() {
  const context = useContext(ScopeContext);
  if (!context) throw new Error("useScope harus dipakai di dalam ScopeProvider");
  return context;
}

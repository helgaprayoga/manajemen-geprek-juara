import { createContext } from "react";

import type { ScopeContextValue } from "@/lib/scope";

export const ScopeContext = createContext<ScopeContextValue | null>(null);

import { Navigate, Outlet } from "react-router-dom";

import { FullPageLoader } from "@/components/FullPageLoader";
import { useAuth } from "@/lib/auth";

export function ProtectedRoute() {
  const { user, loading } = useAuth();

  if (loading) return <FullPageLoader />;
  if (!user) return <Navigate to="/login" replace />;
  return <Outlet />;
}

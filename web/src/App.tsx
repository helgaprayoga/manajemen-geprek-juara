import { Route, Routes } from "react-router-dom";

import { AppShell } from "@/components/AppShell";
import { DashboardPage } from "@/pages/DashboardPage";
import { ForbiddenPage } from "@/pages/ForbiddenPage";
import { LoginPage } from "@/pages/LoginPage";
import { NotFoundPage } from "@/pages/NotFoundPage";
import { PlaceholderPage } from "@/pages/PlaceholderPage";
import { PermissionRoute } from "@/routes/PermissionRoute";
import { ProtectedRoute } from "@/routes/ProtectedRoute";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />

      <Route element={<ProtectedRoute />}>
        <Route element={<AppShell />}>
          <Route index element={<DashboardPage />} />
          <Route
            path="stok"
            element={
              <PermissionRoute permission="org.read">
                <PlaceholderPage title="Stok & Bahan" />
              </PermissionRoute>
            }
          />
          <Route path="pesanan" element={<PlaceholderPage title="Pesanan" />} />
          <Route
            path="approval"
            element={
              <PermissionRoute permission="approvals.read">
                <PlaceholderPage title="Approval" />
              </PermissionRoute>
            }
          />
          <Route
            path="laporan"
            element={
              <PermissionRoute permission="reports.read">
                <PlaceholderPage title="Laporan" />
              </PermissionRoute>
            }
          />
          <Route
            path="knowledge"
            element={
              <PermissionRoute permission="knowledge.read">
                <PlaceholderPage title="Knowledge" />
              </PermissionRoute>
            }
          />
          <Route
            path="dss"
            element={
              <PermissionRoute permission="decision.read">
                <PlaceholderPage title="Rekomendasi DSS" />
              </PermissionRoute>
            }
          />
          <Route
            path="expert"
            element={
              <PermissionRoute permission="expert.read">
                <PlaceholderPage title="Expert System" />
              </PermissionRoute>
            }
          />
          <Route
            path="eksekutif"
            element={
              <PermissionRoute permission="executive.read">
                <PlaceholderPage title="Executive Information System" />
              </PermissionRoute>
            }
          />
          <Route
            path="pengguna"
            element={
              <PermissionRoute permission="users.read">
                <PlaceholderPage title="Pengguna & Hak Akses" />
              </PermissionRoute>
            }
          />
          <Route path="pengaturan" element={<PlaceholderPage title="Pengaturan" />} />
        </Route>
      </Route>

      <Route path="/403" element={<ForbiddenPage />} />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}

import { Navigate, Route, Routes } from "react-router-dom";

import { AppShell } from "@/components/AppShell";
import { CatalogPage } from "@/features/catalog/pages/CatalogPage";
import { DistributionPage } from "@/features/distribution/pages/DistributionPage";
import { DecisionPage } from "@/features/decision/pages/DecisionPage";
import { ExpertPage } from "@/features/expert/pages/ExpertPage";
import { InventoryPage } from "@/features/inventory/pages/InventoryPage";
import { KnowledgePage } from "@/features/knowledge/pages/KnowledgePage";
import { OrganizationPage } from "@/features/organization/pages/OrganizationPage";
import { ProcurementPage } from "@/features/procurement/pages/ProcurementPage";
import { ReportsPage } from "@/features/reporting/pages/ReportsPage";
import { OrdersPage } from "@/features/sales/pages/OrdersPage";
import { ApprovalPage } from "@/features/workflow/pages/ApprovalPage";
import { AnnouncementsPage } from "@/features/announcement/pages/AnnouncementsPage";
import { NotificationsPage } from "@/features/announcement/pages/NotificationsPage";
import { IdentityAdminPage } from "@/features/identity/pages/IdentityAdminPage";
import { WorkforcePage } from "@/features/workforce/pages/WorkforcePage";
import { ExecutivePage } from "@/features/executive/pages/ExecutivePage";
import { ChangePasswordPage } from "@/features/account/pages/ChangePasswordPage";
import { ProfilePage } from "@/features/account/pages/ProfilePage";
import { SettingsPage } from "@/features/account/pages/SettingsPage";
import { ForbiddenPage } from "@/pages/ForbiddenPage";
import { LoginPage } from "@/pages/LoginPage";
import { NotFoundPage } from "@/pages/NotFoundPage";
import { PermissionRoute } from "@/routes/PermissionRoute";
import { ProtectedRoute } from "@/routes/ProtectedRoute";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />

      <Route element={<ProtectedRoute />}>
        <Route element={<AppShell />}>
          <Route index element={<ExecutivePage />} />
          <Route
            path="stok"
            element={
              <PermissionRoute permission="org.read">
                <InventoryPage />
              </PermissionRoute>
            }
          />
          <Route
            path="permintaan-stok"
            element={
              <PermissionRoute permission="org.read">
                <DistributionPage section="requests" />
              </PermissionRoute>
            }
          />
          <Route
            path="penerimaan"
            element={
              <PermissionRoute permission="org.read">
                <DistributionPage section="receiving" />
              </PermissionRoute>
            }
          />
          <Route
            path="pesanan-supplier"
            element={
              <PermissionRoute permission="org.read">
                <ProcurementPage section="supplier-orders" />
              </PermissionRoute>
            }
          />
          <Route
            path="opname"
            element={
              <PermissionRoute permission="org.read">
                <DistributionPage section="opname" />
              </PermissionRoute>
            }
          />
          <Route
            path="pengiriman"
            element={
              <PermissionRoute permission="org.read">
                <DistributionPage section="shipments" />
              </PermissionRoute>
            }
          />
          <Route
            path="purchase-orders"
            element={
              <PermissionRoute permission="org.read">
                <ProcurementPage section="purchase-orders" />
              </PermissionRoute>
            }
          />
          <Route
            path="pengeluaran"
            element={
              <PermissionRoute permission="org.read">
                <ProcurementPage section="expenses" />
              </PermissionRoute>
            }
          />
          <Route path="pesanan" element={<OrdersPage />} />
          <Route
            path="master/menu"
            element={
              <PermissionRoute permission="users.read">
                <CatalogPage section="master-menu" />
              </PermissionRoute>
            }
          />
          <Route
            path="master/bahan"
            element={
              <PermissionRoute permission="users.read">
                <CatalogPage section="master-items" />
              </PermissionRoute>
            }
          />
          <Route
            path="master/organisasi"
            element={
              <PermissionRoute permission="users.read">
                <OrganizationPage />
              </PermissionRoute>
            }
          />
          <Route
            path="master/supplier"
            element={
              <PermissionRoute permission="approvals.read">
                <ProcurementPage section="suppliers" />
              </PermissionRoute>
            }
          />
          <Route
            path="approval"
            element={
              <PermissionRoute permission="approvals.read">
                <ApprovalPage />
              </PermissionRoute>
            }
          />
          <Route
            path="pengumuman"
            element={
              <PermissionRoute permission="users.read">
                <AnnouncementsPage />
              </PermissionRoute>
            }
          />
          <Route path="notifikasi" element={<NotificationsPage />} />
          <Route
            path="shift"
            element={
              <PermissionRoute permission="org.read">
                <WorkforcePage section="shift" />
              </PermissionRoute>
            }
          />
          <Route
            path="absensi"
            element={
              <PermissionRoute permission="org.read">
                <WorkforcePage section="attendance" />
              </PermissionRoute>
            }
          />
          <Route
            path="cuti"
            element={
              <PermissionRoute permission="org.read">
                <WorkforcePage section="leave" />
              </PermissionRoute>
            }
          />
          <Route
            path="laporan"
            element={
              <PermissionRoute permission="reports.read">
                <ReportsPage />
              </PermissionRoute>
            }
          />
          <Route
            path="knowledge"
            element={
              <PermissionRoute permission="knowledge.read">
                <KnowledgePage />
              </PermissionRoute>
            }
          />
          <Route
            path="dss"
            element={
              <PermissionRoute permission="decision.read">
                <DecisionPage />
              </PermissionRoute>
            }
          />
          <Route
            path="expert"
            element={
              <PermissionRoute permission="expert.read">
                <ExpertPage />
              </PermissionRoute>
            }
          />
          <Route
            path="eksekutif"
            element={
              <PermissionRoute permission="executive.read">
                <Navigate to="/" replace />
              </PermissionRoute>
            }
          />
          <Route
            path="pengguna"
            element={
              <PermissionRoute permission="users.read">
                <IdentityAdminPage section="users" />
              </PermissionRoute>
            }
          />
          <Route
            path="cakupan-pengguna"
            element={
              <PermissionRoute permission="users.read">
                <IdentityAdminPage section="scope" />
              </PermissionRoute>
            }
          />
          <Route
            path="audit-log"
            element={
              <PermissionRoute permission="users.read">
                <IdentityAdminPage section="audit" />
              </PermissionRoute>
            }
          />
          <Route path="profil" element={<ProfilePage />} />
          <Route path="ganti-password" element={<ChangePasswordPage />} />
          <Route path="pengaturan" element={<SettingsPage />} />
        </Route>
      </Route>

      <Route path="/403" element={<ForbiddenPage />} />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}

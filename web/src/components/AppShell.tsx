import { useQuery } from "@tanstack/react-query";
import {
  ArrowDownToLine,
  BarChart3,
  Activity,
  Bell,
  BookOpen,
  ChevronDown,
  ClipboardCheck,
  ClipboardList,
  Clock3,
  FileText,
  HelpCircle,
  KeyRound,
  LayoutDashboard,
  LogOut,
  Menu,
  Megaphone,
  Package,
  Search,
  Settings,
  ShoppingCart,
  Sparkles,
  Stethoscope,
  ShieldCheck,
  Truck,
  UserCheck,
  Users,
  Wallet,
  X,
  type LucideIcon,
} from "lucide-react";
import { Link, NavLink, Outlet } from "react-router-dom";
import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { NOTIFICATION_COUNT_EVENT, NOTIFICATION_UNREAD_KEY } from "@/lib/notification-contract";
import { cn, hasPermission, initials } from "@/lib/utils";
import { useScope } from "@/lib/use-scope";

interface NavItem {
  to: string;
  label: string;
  icon: LucideIcon;
  group: "Utama" | "Insight" | "Operasional" | "Admin";
  permission?: string;
}

const NAV: NavItem[] = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard, group: "Utama" },
  { to: "/pesanan", label: "Pesanan", icon: ShoppingCart, group: "Utama" },
  { to: "/stok", label: "Stok & Bahan", icon: Package, group: "Utama", permission: "org.read" },
  {
    to: "/laporan",
    label: "Laporan",
    icon: BarChart3,
    group: "Insight",
    permission: "reports.read",
  },
  {
    to: "/dss",
    label: "Rekomendasi",
    icon: Sparkles,
    group: "Insight",
    permission: "decision.read",
  },
  {
    to: "/expert",
    label: "Expert",
    icon: Stethoscope,
    group: "Insight",
    permission: "expert.read",
  },
  {
    to: "/permintaan-stok",
    label: "Permintaan Stok",
    icon: ClipboardList,
    group: "Operasional",
    permission: "org.read",
  },
  {
    to: "/penerimaan",
    label: "Goods Receipt",
    icon: ArrowDownToLine,
    group: "Operasional",
    permission: "org.read",
  },
  {
    to: "/pesanan-supplier",
    label: "Bahan Segar",
    icon: Truck,
    group: "Operasional",
    permission: "org.read",
  },
  {
    to: "/opname",
    label: "Stok Opname",
    icon: ClipboardCheck,
    group: "Operasional",
    permission: "org.read",
  },
  {
    to: "/pengiriman",
    label: "Delivery Order",
    icon: Truck,
    group: "Operasional",
    permission: "org.read",
  },
  {
    to: "/purchase-orders",
    label: "Purchase Order",
    icon: FileText,
    group: "Operasional",
    permission: "org.read",
  },
  {
    to: "/pengeluaran",
    label: "Biaya Operasional",
    icon: Wallet,
    group: "Operasional",
    permission: "org.read",
  },
  {
    to: "/approval",
    label: "Approval",
    icon: ClipboardCheck,
    group: "Operasional",
    permission: "approvals.read",
  },
  {
    to: "/pengumuman",
    label: "Pengumuman",
    icon: Megaphone,
    group: "Operasional",
    permission: "users.read",
  },
  {
    to: "/shift",
    label: "Jadwal Shift",
    icon: Clock3,
    group: "Operasional",
    permission: "org.read",
  },
  {
    to: "/absensi",
    label: "Rekap Absensi",
    icon: UserCheck,
    group: "Operasional",
    permission: "org.read",
  },
  { to: "/cuti", label: "Cuti & Izin", icon: Clock3, group: "Operasional", permission: "org.read" },
  {
    to: "/knowledge",
    label: "Knowledge",
    icon: BookOpen,
    group: "Operasional",
    permission: "knowledge.read",
  },
  {
    to: "/master/menu",
    label: "Master Menu",
    icon: Sparkles,
    group: "Admin",
    permission: "users.read",
  },
  {
    to: "/master/bahan",
    label: "Master Bahan",
    icon: Package,
    group: "Admin",
    permission: "users.read",
  },
  {
    to: "/master/organisasi",
    label: "Master Organisasi",
    icon: Users,
    group: "Admin",
    permission: "users.read",
  },
  {
    to: "/master/supplier",
    label: "Usulan Supplier",
    icon: ShieldCheck,
    group: "Admin",
    permission: "approvals.read",
  },
  { to: "/pengguna", label: "Pengguna", icon: Users, group: "Admin", permission: "users.read" },
  {
    to: "/cakupan-pengguna",
    label: "Cakupan Akses",
    icon: KeyRound,
    group: "Admin",
    permission: "users.read",
  },
  {
    to: "/audit-log",
    label: "Audit Log",
    icon: Activity,
    group: "Admin",
    permission: "users.read",
  },
  { to: "/pengaturan", label: "Pengaturan", icon: Settings, group: "Admin" },
];

const NAV_GROUPS: NavItem["group"][] = ["Utama", "Insight", "Operasional", "Admin"];

const ROLE_LABEL: Record<string, string> = {
  owner: "Owner",
  admin_pusat: "Admin Pusat",
  finance: "Finance",
  procurement: "Procurement",
  gudang_pusat: "Gudang Pusat",
  area_manager: "Area Manager",
  store_manager: "Store Manager",
  staf_gudang: "Staf Gudang",
  kasir: "Kasir",
};

function roleLabel(roles: string[]) {
  if (roles.length === 0) return "Pengguna";
  return roles.map((role) => ROLE_LABEL[role] ?? role).join(", ");
}

export function AppShell() {
  const { user, me, logout } = useAuth();
  const [open, setOpen] = useState(false);
  const [branchSelectOpen, setBranchSelectOpen] = useState(false);
  const [unreadNotifications, setUnreadNotifications] = useState(() =>
    Number(localStorage.getItem(NOTIFICATION_UNREAD_KEY) ?? "3"),
  );
  const { branchId, setBranchId } = useScope();

  useEffect(() => {
    const updateCount = (event: Event) => {
      const count = (event as CustomEvent<number>).detail;
      setUnreadNotifications(count);
    };
    window.addEventListener(NOTIFICATION_COUNT_EVENT, updateCount);
    return () => window.removeEventListener(NOTIFICATION_COUNT_EVENT, updateCount);
  }, []);

  const permissions = user?.permissions ?? [];
  const canReadOrg = hasPermission(permissions, "org.read");

  const branches = useQuery({
    queryKey: ["branches"],
    queryFn: api.branches,
    enabled: canReadOrg,
    retry: false,
  });

  const health = useQuery({
    queryKey: ["health"],
    queryFn: api.health,
    refetchInterval: 60_000,
    retry: false,
  });

  const nav = NAV.filter((item) => !item.permission || hasPermission(permissions, item.permission));

  return (
    <div className="min-h-screen bg-bg lg:flex">
      {open && (
        <button
          type="button"
          aria-label="Tutup menu"
          className="fixed inset-0 z-30 bg-ink/30 lg:hidden"
          onClick={() => setOpen(false)}
        />
      )}

      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-40 flex w-64 shrink-0 flex-col border-r border-border bg-surface transition-transform lg:sticky lg:top-0 lg:h-screen lg:translate-x-0",
          open ? "translate-x-0" : "-translate-x-full",
        )}
      >
        <div className="flex h-16 items-center justify-between px-3">
          <NavLink to="/" className="flex items-center gap-3" onClick={() => setOpen(false)}>
            <span className="grid h-10 w-10 place-items-center rounded-[12px] bg-brand font-display text-sm font-extrabold text-white">
              GJ
            </span>
            <span>
              <span className="block font-display text-base font-bold leading-tight text-ink">
                Geprek Juara
              </span>
              <span className="block text-[10px] font-semibold uppercase tracking-[0.18em] text-muted">
                Manajemen
              </span>
            </span>
          </NavLink>
          <button
            type="button"
            className="grid h-9 w-9 place-items-center rounded-control text-muted hover:bg-surface-2 lg:hidden"
            aria-label="Tutup sidebar"
            onClick={() => setOpen(false)}
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 space-y-5 overflow-y-auto px-3 py-4" aria-label="Navigasi utama">
          {NAV_GROUPS.map((group) => {
            const groupItems = nav.filter((item) => item.group === group);
            if (groupItems.length === 0) return null;
            return (
              <div key={group} className="space-y-1">
                <p className="px-3 pb-1.5 text-[10px] font-semibold uppercase tracking-[0.18em] text-muted-2">
                  {group}
                </p>
                {groupItems.map((item) => {
                  const Icon = item.icon;
                  return (
                    <NavLink
                      key={item.to}
                      to={item.to}
                      end={item.to === "/"}
                      onClick={() => setOpen(false)}
                      className={({ isActive }) =>
                        cn(
                          "flex items-center gap-3 rounded-control px-3 py-2.5 text-sm font-medium transition-colors",
                          isActive
                            ? "bg-brand-soft text-brand"
                            : "text-ink-2 hover:bg-surface-2 hover:text-ink",
                        )
                      }
                    >
                      <Icon className="h-[18px] w-[18px] shrink-0" />
                      <span>{item.label}</span>
                    </NavLink>
                  );
                })}
              </div>
            );
          })}
        </nav>

        <div className="border-t border-border p-3">
          <div className="flex items-center gap-3 rounded-control bg-surface-2 p-2.5">
            <span className="grid h-9 w-9 shrink-0 place-items-center rounded-full bg-brand text-xs font-bold text-white">
              {initials(user?.full_name ?? "")}
            </span>
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-semibold text-ink">{user?.full_name}</p>
              <p className="truncate text-xs text-muted">{roleLabel(user?.roles ?? [])}</p>
            </div>
            <button
              type="button"
              onClick={logout}
              aria-label="Keluar"
              className="grid h-8 w-8 place-items-center rounded-control text-muted hover:bg-surface hover:text-danger-ink"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </div>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-16 items-center gap-3 border-b border-border bg-surface px-4 sm:px-6">
          <button
            type="button"
            className="grid h-9 w-9 place-items-center rounded-control text-ink-2 hover:bg-surface-2 lg:hidden"
            aria-label="Buka menu"
            onClick={() => setOpen(true)}
          >
            <Menu className="h-5 w-5" />
          </button>

          <div className="relative hidden sm:block">
            <select
              value={branchId}
              onChange={(event) => {
                setBranchId(event.target.value);
                setBranchSelectOpen(false);
              }}
              onFocus={() => setBranchSelectOpen(true)}
              onBlur={() => setBranchSelectOpen(false)}
              onKeyDown={(event) => {
                if (event.key === "Escape" || event.key === "Enter") setBranchSelectOpen(false);
              }}
              className="no-native-dropdown h-9 appearance-none rounded-control border border-border-strong bg-surface pl-3 pr-9 text-sm font-medium text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/20"
            >
              <option value="all">{me?.scope_all ? "Semua cabang" : "Cabang saya"}</option>
              {branches.data?.map((branch) => (
                <option key={branch.id} value={String(branch.id)}>
                  {branch.name}
                </option>
              ))}
            </select>
            <ChevronDown
              className={`pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted transition-transform duration-150 ${branchSelectOpen ? "rotate-180" : ""}`}
            />
          </div>

          <div className="relative ml-auto hidden w-64 md:block">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-2" />
            <input
              type="search"
              placeholder="Cari menu, pesanan, cabang..."
              className="h-9 w-full rounded-control border border-border-strong bg-surface-2 pl-9 pr-3 text-sm text-ink placeholder:text-muted-2 focus:bg-surface focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/20"
            />
          </div>

          <div className="flex items-center gap-1.5">
            <span
              className={cn(
                "mr-1 hidden h-2 w-2 rounded-full sm:block",
                health.data?.status === "ok" ? "bg-chart-green" : "bg-chart-amber",
              )}
            />
            <span className="mr-2 hidden text-xs text-muted sm:block">
              {health.data?.status === "ok" ? "Sistem normal" : "Sistem terganggu"}
            </span>
            <button
              type="button"
              aria-label="Bantuan"
              className="grid h-9 w-9 place-items-center rounded-control text-muted hover:bg-surface-2 hover:text-ink"
            >
              <HelpCircle className="h-[18px] w-[18px]" />
            </button>
            <Link
              to="/notifikasi"
              aria-label="Notifikasi"
              className="relative grid h-9 w-9 place-items-center rounded-control text-muted hover:bg-surface-2 hover:text-ink"
            >
              <Bell className="h-[18px] w-[18px]" />
              {unreadNotifications > 0 && (
                <span className="absolute -right-1 -top-1 z-10 grid h-4 w-5 place-items-center rounded-full border-2 border-surface bg-brand text-[9px] font-bold leading-3 text-white">
                  {unreadNotifications > 9 ? "9+" : unreadNotifications}
                </span>
              )}
            </Link>
            <Link
              to="/profil"
              aria-label="Buka profil"
              className="ml-1 grid h-9 w-9 place-items-center rounded-full bg-brand text-xs font-bold text-white hover:bg-brand-strong"
            >
              {initials(user?.full_name ?? "")}
            </Link>
          </div>
        </header>

        <main className="mx-auto w-full max-w-content flex-1 p-4 sm:p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

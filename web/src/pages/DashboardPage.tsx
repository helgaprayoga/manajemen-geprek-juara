import { useQuery } from "@tanstack/react-query";
import {
  ArrowDownRight,
  ArrowUpRight,
  CircleAlert,
  CircleCheck,
  ClipboardList,
  Package,
  ReceiptText,
  TrendingUp,
  Wallet,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { cn, hasPermission } from "@/lib/utils";

const REVENUE = [
  { month: "Jan", omzet: 1820, target: 1900 },
  { month: "Feb", omzet: 1950, target: 2000 },
  { month: "Mar", omzet: 2110, target: 2100 },
  { month: "Apr", omzet: 2050, target: 2200 },
  { month: "Mei", omzet: 2280, target: 2300 },
  { month: "Jun", omzet: 2410, target: 2400 },
  { month: "Jul", omzet: 2350, target: 2500 },
  { month: "Agu", omzet: 2520, target: 2550 },
  { month: "Sep", omzet: 2610, target: 2600 },
  { month: "Okt", omzet: 2700, target: 2700 },
  { month: "Nov", omzet: 2840, target: 2800 },
  { month: "Des", omzet: 0, target: 2950 },
];

const SALES_CHANNELS = [
  { name: "Makan di tempat", value: 46, color: "var(--chart-red)" },
  { name: "Bawa pulang", value: 31, color: "var(--chart-orange)" },
  { name: "Pesanan pelanggan", value: 23, color: "var(--chart-green)" },
];

const KPIS = [
  {
    label: "Omzet bulan ini",
    value: "Rp 2,84 M",
    delta: "+12,4%",
    trend: "up" as const,
    hint: "vs bulan lalu",
    icon: Wallet,
  },
  {
    label: "Laba kotor",
    value: "Rp 612 jt",
    delta: "+8,1%",
    trend: "up" as const,
    hint: "margin 21,5%",
    icon: TrendingUp,
  },
  {
    label: "Food cost",
    value: "31,8%",
    delta: "-0,6%",
    trend: "down" as const,
    hint: "target ≤ 33%",
    icon: Package,
  },
  {
    label: "Transaksi",
    value: "18.420",
    delta: "+5,2%",
    trend: "up" as const,
    hint: "rata-rata Rp 154 rb",
    icon: ReceiptText,
  },
];

const ALERTS = [
  {
    title: "Stok ayam fillet di bawah minimum",
    detail: "Gudang Pusat · sisa 42 kg dari minimum 80 kg",
    tone: "danger",
    icon: CircleAlert,
  },
  {
    title: "3 pengajuan pembelian menunggu approval",
    detail: "Procurement · total Rp 48,2 jt",
    tone: "warning",
    icon: ClipboardList,
  },
  {
    title: "Sinkronisasi EIS selesai",
    detail: "Snapshot terakhir 2 menit lalu · 7 database",
    tone: "success",
    icon: CircleCheck,
  },
] as const;

const BRANCH_METRICS: Record<
  string,
  { omzet: string; transaksi: string; foodCost: string; status: "Sehat" | "Perlu perhatian" }
> = {
  KMG: { omzet: "Rp 1,12 M", transaksi: "7.240", foodCost: "31,2%", status: "Sehat" },
  TBT: { omzet: "Rp 980 jt", transaksi: "6.180", foodCost: "32,4%", status: "Sehat" },
  DGO: { omzet: "Rp 742 jt", transaksi: "5.000", foodCost: "34,1%", status: "Perlu perhatian" },
};

const TONE_CLASS = {
  danger: "bg-danger-soft text-danger-ink",
  warning: "bg-warning-soft text-warning-ink",
  success: "bg-success-soft text-success-ink",
};

export function DashboardPage() {
  const { user } = useAuth();
  const permissions = user?.permissions ?? [];
  const firstName = user?.full_name?.split(" ")[0] ?? "Tim";

  const branches = useQuery({
    queryKey: ["branches"],
    queryFn: api.branches,
    enabled: hasPermission(permissions, "org.read"),
    retry: false,
  });

  const today = new Date().toLocaleDateString("id-ID", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-muted">
            Ringkasan
          </p>
          <h1 className="mt-1 font-display text-2xl font-bold text-ink sm:text-3xl">
            Selamat datang, {firstName}
          </h1>
          <p className="mt-1 text-sm text-muted">
            Pantau performa cabang dan sinyal operasional hari ini.
          </p>
        </div>
        <div className="flex items-center gap-2 text-xs text-muted">
          <span className="h-2 w-2 rounded-full bg-chart-green" />
          Data per {today}
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {KPIS.map((kpi) => {
          const Icon = kpi.icon;
          return (
            <div
              key={kpi.label}
              className="rounded-card border border-border bg-surface p-4 shadow-card sm:p-5"
            >
              <div className="flex items-start justify-between gap-3">
                <p className="text-sm font-medium text-muted">{kpi.label}</p>
                <span className="grid h-9 w-9 shrink-0 place-items-center rounded-control bg-surface-2 text-ink-2">
                  <Icon className="h-[18px] w-[18px]" />
                </span>
              </div>
              <p className="mt-3 font-display text-xl font-bold tabular text-ink sm:text-2xl">{kpi.value}</p>
              <div className="mt-2 flex items-center gap-2 text-xs">
                <span
                  className={cn(
                    "inline-flex items-center gap-0.5 font-semibold",
                    kpi.trend === "up" ? "text-success-ink" : "text-success-ink",
                  )}
                >
                  {kpi.trend === "up" ? (
                    <ArrowUpRight className="h-3.5 w-3.5" />
                  ) : (
                    <ArrowDownRight className="h-3.5 w-3.5" />
                  )}
                  {kpi.delta}
                </span>
                <span className="text-muted">{kpi.hint}</span>
              </div>
            </div>
          );
        })}
      </div>

      <div className="grid gap-4 xl:grid-cols-[1.6fr_1fr]">
        <Card>
          <CardHeader>
            <div>
              <CardTitle>Omzet vs target</CardTitle>
              <p className="mt-0.5 text-xs text-muted">12 bulan terakhir, dalam juta rupiah</p>
            </div>
            <Badge variant="brand">2026</Badge>
          </CardHeader>
          <CardContent className="h-[300px] pt-4">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={REVENUE} barGap={4} margin={{ top: 4, right: 4, left: -12, bottom: 0 }}>
                <CartesianGrid vertical={false} stroke="#f0f0f2" />
                <XAxis
                  dataKey="month"
                  axisLine={false}
                  tickLine={false}
                  tick={{ fontSize: 12, fill: "#71717a" }}
                />
                <YAxis
                  axisLine={false}
                  tickLine={false}
                  tick={{ fontSize: 12, fill: "#71717a" }}
                  width={36}
                />
                <Tooltip
                  cursor={{ fill: "rgba(20,20,23,0.03)" }}
                  contentStyle={{
                    borderRadius: 10,
                    border: "1px solid #e3e3e6",
                    fontSize: 12,
                    boxShadow: "0 6px 20px rgba(16,16,20,.06)",
                  }}
                  formatter={(value) => [`Rp ${Number(value).toLocaleString("id-ID")} jt`, ""]}
                />
                <Bar dataKey="target" name="Target" fill="#e4e4e7" radius={[6, 6, 0, 0]} />
                <Bar dataKey="omzet" name="Omzet" fill="var(--chart-red)" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Sinyal operasional</CardTitle>
            <Badge variant="warning">3 baru</Badge>
          </CardHeader>
          <CardContent className="space-y-3">
            {ALERTS.map((alert) => {
              const Icon = alert.icon;
              return (
                <div
                  key={alert.title}
                  className="flex gap-3 rounded-control border border-border p-3"
                >
                  <span
                    className={cn(
                      "mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-full",
                      TONE_CLASS[alert.tone],
                    )}
                  >
                    <Icon className="h-4 w-4" />
                  </span>
                  <div className="min-w-0">
                    <p className="text-sm font-semibold leading-snug text-ink">{alert.title}</p>
                    <p className="mt-0.5 text-xs leading-relaxed text-muted">{alert.detail}</p>
                  </div>
                </div>
              );
            })}
            <button
              type="button"
              className="w-full rounded-control border border-border py-2 text-xs font-semibold text-ink-2 hover:bg-surface-2"
            >
              Lihat semua sinyal
            </button>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-4 xl:grid-cols-[1.6fr_1fr]">
        <Card>
          <CardHeader>
            <CardTitle>Performa cabang</CardTitle>
            <Badge variant="neutral">{branches.data?.length ?? 0} cabang</Badge>
          </CardHeader>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Cabang</TableHead>
                <TableHead>Omzet</TableHead>
                <TableHead>Transaksi</TableHead>
                <TableHead>Food cost</TableHead>
                <TableHead>Status</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {(branches.data ?? []).map((branch) => {
                const metric = BRANCH_METRICS[branch.code];
                return (
                  <TableRow key={branch.id}>
                    <TableCell>
                      <div className="flex items-center gap-2.5">
                        <span className="grid h-8 w-8 place-items-center rounded-control bg-brand-soft text-[10px] font-bold text-brand">
                          {branch.code}
                        </span>
                        <span className="font-semibold text-ink">{branch.name}</span>
                      </div>
                    </TableCell>
                    <TableCell className="tabular">{metric?.omzet ?? "—"}</TableCell>
                    <TableCell className="tabular">{metric?.transaksi ?? "—"}</TableCell>
                    <TableCell className="tabular">{metric?.foodCost ?? "—"}</TableCell>
                    <TableCell>
                      <Badge variant={metric?.status === "Sehat" ? "success" : "warning"}>
                        {metric?.status ?? "—"}
                      </Badge>
                    </TableCell>
                  </TableRow>
                );
              })}
              {(branches.data ?? []).length === 0 && (
                <TableRow>
                  <TableCell colSpan={5} className="py-8 text-center text-muted">
                    Tidak ada cabang dalam cakupan akses.
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </Card>

        <Card>
          <CardHeader>
            <div>
              <CardTitle>Kanal penjualan</CardTitle>
              <p className="mt-0.5 text-xs text-muted">Distribusi transaksi bulan ini</p>
            </div>
            <Badge variant="brand">18.420 transaksi</Badge>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-5">
              <div className="h-[168px] w-[168px] shrink-0">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={SALES_CHANNELS}
                      dataKey="value"
                      nameKey="name"
                      innerRadius={54}
                      outerRadius={78}
                      paddingAngle={3}
                      stroke="none"
                    >
                      {SALES_CHANNELS.map((channel) => (
                        <Cell key={channel.name} fill={channel.color} />
                      ))}
                    </Pie>
                    <Tooltip
                      formatter={(value) => [`${value}%`, "Transaksi"]}
                      contentStyle={{
                        borderRadius: 10,
                        border: "1px solid #e3e3e6",
                        fontSize: 12,
                        boxShadow: "0 6px 20px rgba(16,16,20,.06)",
                      }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div className="min-w-0 flex-1 space-y-3">
                {SALES_CHANNELS.map((channel) => (
                  <div key={channel.name} className="flex items-center justify-between gap-3 text-sm">
                    <span className="flex min-w-0 items-center gap-2 text-ink-2">
                      <span className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ backgroundColor: channel.color }} />
                      <span className="truncate">{channel.name}</span>
                    </span>
                    <span className="font-semibold tabular text-ink">{channel.value}%</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="mt-4 rounded-control bg-surface-2 px-3 py-2 text-xs text-muted">
              Makan di tempat masih menjadi kontributor transaksi terbesar.
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

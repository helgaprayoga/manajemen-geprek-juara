import {
  AlertTriangle,
  BarChart3,
  CheckCircle2,
  ChevronRight,
  CircleDollarSign,
  FileWarning,
  Map,
  Package,
  Printer,
  ReceiptText,
  RefreshCw,
  TrendingUp,
  Wallet,
} from "lucide-react";
import { useMemo, useState } from "react";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { useAuth } from "@/lib/auth";

type PeriodCompare = "Bulan lalu" | "Tahun lalu";
type DrillLevel = "Pusat" | "Area" | "Cabang" | "Harian" | "Transaksi";

const TREND = [
  { label: "Jun", current: 2.41, previous: 2.18 },
  { label: "Jul", current: 2.35, previous: 2.21 },
  { label: "Agu", current: 2.52, previous: 2.34 },
  { label: "Sep", current: 2.61, previous: 2.46 },
  { label: "Okt", current: 2.7, previous: 2.55 },
  { label: "Nov", current: 2.84, previous: 2.62 },
];

const AREAS = [
  {
    name: "Jakarta",
    branches: "2 cabang",
    revenue: "Rp 1,92 M",
    growth: "+14,2%",
    foodCost: "30,8%",
    status: "Sehat",
  },
  {
    name: "Bandung",
    branches: "1 cabang",
    revenue: "Rp 920 jt",
    growth: "+8,6%",
    foodCost: "33,4%",
    status: "Perhatian",
  },
];

const BRANCHES = [
  {
    name: "Kemang",
    area: "Jakarta",
    revenue: "Rp 1,04 M",
    growth: "+16,8%",
    foodCost: "31,8%",
    status: "Sehat",
  },
  {
    name: "Tebet",
    area: "Jakarta",
    revenue: "Rp 880 jt",
    growth: "+11,4%",
    foodCost: "29,6%",
    status: "Sehat",
  },
  {
    name: "Dago",
    area: "Bandung",
    revenue: "Rp 920 jt",
    growth: "+8,6%",
    foodCost: "33,4%",
    status: "Perhatian",
  },
];

const DAILY = [
  {
    date: "30 Nov",
    revenue: "Rp 48,6 jt",
    transactions: "318",
    average: "Rp 153 rb",
    status: "Sehat",
  },
  {
    date: "29 Nov",
    revenue: "Rp 46,2 jt",
    transactions: "301",
    average: "Rp 153 rb",
    status: "Sehat",
  },
  {
    date: "28 Nov",
    revenue: "Rp 43,8 jt",
    transactions: "287",
    average: "Rp 153 rb",
    status: "Perhatian",
  },
  {
    date: "27 Nov",
    revenue: "Rp 42,1 jt",
    transactions: "279",
    average: "Rp 151 rb",
    status: "Sehat",
  },
];

const TRANSACTIONS = [
  { id: "KMG-1004", time: "20.42 WIB", branch: "Kemang", amount: "Rp 42.000", channel: "Kasir" },
  {
    id: "PES-0104",
    time: "20.38 WIB",
    branch: "Kemang",
    amount: "Rp 46.000",
    channel: "Pelanggan",
  },
  { id: "TBT-0902", time: "20.31 WIB", branch: "Tebet", amount: "Rp 68.000", channel: "Kasir" },
];

function statusVariant(status: string) {
  return status === "Sehat"
    ? ("success" as const)
    : status === "Kritis"
      ? ("danger" as const)
      : ("warning" as const);
}

export function ExecutivePage() {
  const { user } = useAuth();
  const isAreaManager = user?.roles.includes("area_manager") ?? false;
  const [compare, setCompare] = useState<PeriodCompare>("Bulan lalu");
  const [level, setLevel] = useState<DrillLevel>("Pusat");
  const [selectedArea, setSelectedArea] = useState<string | null>(null);
  const [selectedBranch, setSelectedBranch] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const visibleBranches = isAreaManager
    ? BRANCHES.filter((branch) => branch.area === "Jakarta")
    : BRANCHES;
  const chartData = useMemo(
    () =>
      TREND.map((row) => ({
        ...row,
        previous: compare === "Bulan lalu" ? row.previous : row.previous * 0.91,
      })),
    [compare],
  );

  function drillArea(name: string) {
    setSelectedArea(name);
    setLevel("Area");
  }

  function drillBranch(name: string) {
    setSelectedBranch(name);
    setLevel("Cabang");
  }

  function drillDaily() {
    setLevel("Harian");
  }

  function drillTransactions() {
    setLevel("Transaksi");
  }

  function resetDrill() {
    setLevel("Pusat");
    setSelectedArea(null);
    setSelectedBranch(null);
  }

  return (
    <div className="space-y-6 print:space-y-3">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-muted-2">
            Ringkasan bisnis
          </p>
          <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-ink sm:text-3xl">
            Selamat datang di dashboard eksekutif
          </h1>
          <p className="mt-2 max-w-2xl text-sm text-muted">
            Pantau kesehatan bisnis, tren performa, dan sinyal penting dari seluruh cabang.
          </p>
        </div>
        <div className="flex flex-wrap gap-2 print:hidden">
          <Button
            variant="secondary"
            onClick={() => setNotice("Snapshot KPI diperbarui dari sumber EIS.")}
          >
            <RefreshCw className="h-4 w-4" /> Sinkronkan
          </Button>
          <Button onClick={() => window.print()}>
            <Printer className="h-4 w-4" /> Ekspor PDF
          </Button>
        </div>
      </header>
      {notice && (
        <div className="flex items-center justify-between rounded-control border border-success-ink/20 bg-success-soft px-4 py-3 text-sm text-success-ink print:hidden">
          <span className="flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4" /> {notice}
          </span>
          <button
            type="button"
            onClick={() => setNotice(null)}
            className="font-semibold hover:underline"
          >
            Tutup
          </button>
        </div>
      )}
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-6">
        <Metric icon={Wallet} label="Omzet" value="Rp 2,84 M" hint="+12,4%" variant="brand" />
        <Metric
          icon={TrendingUp}
          label="Laba ringkas"
          value="Rp 612 jt"
          hint="Margin 21,5%"
          variant="success"
        />
        <Metric
          icon={Package}
          label="Food cost"
          value="31,8%"
          hint="Target ≤ 33%"
          variant="warning"
        />
        <Metric
          icon={ReceiptText}
          label="Transaksi"
          value="18.420"
          hint="+5,2%"
          variant="neutral"
        />
        <Metric
          icon={CircleDollarSign}
          label="AOV"
          value="Rp 154 rb"
          hint="+3,1%"
          variant="brand"
        />
        <Metric
          icon={BarChart3}
          label="Pertumbuhan"
          value="12,4%"
          hint="vs pembanding"
          variant="success"
        />
      </div>
      <div className="grid gap-5 xl:grid-cols-[1.45fr_.85fr]">
        <Card>
          <CardHeader>
            <div>
              <CardTitle>Tren omzet & pembanding</CardTitle>
              <p className="mt-1 text-xs text-muted">Snapshot bulanan dalam miliar rupiah</p>
            </div>
            <label className="text-xs font-semibold text-muted">
              Bandingkan dengan
              <select
                value={compare}
                onChange={(event) => setCompare(event.target.value as PeriodCompare)}
                className="ml-2 h-9 rounded-control border border-border-strong bg-surface px-2 text-sm text-ink"
              >
                <option>Bulan lalu</option>
                <option>Tahun lalu</option>
              </select>
            </label>
          </CardHeader>
          <CardContent>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <CartesianGrid vertical={false} stroke="var(--border)" />
                  <XAxis
                    dataKey="label"
                    axisLine={false}
                    tickLine={false}
                    tick={{ fill: "var(--muted-2)", fontSize: 11 }}
                  />
                  <YAxis
                    axisLine={false}
                    tickLine={false}
                    tick={{ fill: "var(--muted-2)", fontSize: 11 }}
                    tickFormatter={(value) => `${value} M`}
                  />
                  <Tooltip formatter={(value) => [`Rp ${Number(value).toFixed(2)} M`, "Omzet"]} />
                  <Legend wrapperStyle={{ fontSize: 12, color: "var(--muted)" }} />
                  <Line
                    type="monotone"
                    dataKey="current"
                    stroke="var(--chart-red)"
                    strokeWidth={3}
                    dot={{ r: 3, fill: "var(--chart-red)" }}
                    name="Periode ini"
                  />
                  <Line
                    type="monotone"
                    dataKey="previous"
                    stroke="var(--chart-blue)"
                    strokeWidth={2}
                    strokeDasharray="5 5"
                    dot={false}
                    name={compare}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <div>
              <CardTitle>Komposisi laba</CardTitle>
              <p className="mt-1 text-xs text-muted">Periode snapshot aktif</p>
            </div>
            <CircleDollarSign className="h-5 w-5 text-muted" />
          </CardHeader>
          <CardContent className="space-y-4">
            <ProgressRow label="Pendapatan" value="Rp 2,84 M" width="100%" color="bg-chart-red" />
            <ProgressRow label="Food cost" value="Rp 904 jt" width="31,8%" color="bg-chart-amber" />
            <ProgressRow
              label="Biaya operasional"
              value="Rp 1,32 M"
              width="46,5%"
              color="bg-chart-blue"
            />
            <div className="flex items-center justify-between border-t border-border pt-4">
              <span className="font-semibold text-ink">Laba ringkas</span>
              <span className="font-display text-xl font-bold tabular text-success-ink">
                Rp 612 jt
              </span>
            </div>
          </CardContent>
        </Card>
      </div>
      <Card>
        <CardHeader>
          <div>
            <CardTitle>Drill-down kinerja</CardTitle>
            <p className="mt-1 text-xs text-muted">
              Ikuti langkah berikut untuk melihat data yang lebih detail.
            </p>
          </div>
        </CardHeader>
        <CardContent>
          <div className="mb-5 overflow-x-auto pb-1">
            <div className="flex min-w-max items-center gap-2 text-xs">
              <DrillStep label="1. Semua area" active={level === "Pusat"} onClick={resetDrill} />
              <ChevronRight className="h-3.5 w-3.5 text-muted-2" />
              <DrillStep
                label={selectedArea ? `2. ${selectedArea}` : "2. Pilih area"}
                active={level === "Area"}
                disabled={!selectedArea}
                onClick={() => selectedArea && setLevel("Area")}
              />
              <ChevronRight className="h-3.5 w-3.5 text-muted-2" />
              <DrillStep
                label={selectedBranch ? `3. ${selectedBranch}` : "3. Pilih cabang"}
                active={level === "Cabang"}
                disabled={!selectedBranch}
                onClick={() => selectedBranch && setLevel("Cabang")}
              />
              <ChevronRight className="h-3.5 w-3.5 text-muted-2" />
              <DrillStep
                label="4. Harian"
                active={level === "Harian"}
                disabled={!selectedBranch}
                onClick={() => selectedBranch && setLevel("Harian")}
              />
              <ChevronRight className="h-3.5 w-3.5 text-muted-2" />
              <DrillStep
                label="5. Transaksi"
                active={level === "Transaksi"}
                disabled={!selectedBranch}
                onClick={() => selectedBranch && setLevel("Transaksi")}
              />
            </div>
          </div>
          {level === "Pusat" && (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Area</TableHead>
                  <TableHead>Cabang</TableHead>
                  <TableHead className="text-right">Omzet</TableHead>
                  <TableHead className="text-right">Food cost</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead className="text-right">Drill-down</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {AREAS.filter((area) => !isAreaManager || area.name === "Jakarta").map((area) => (
                  <TableRow key={area.name}>
                    <TableCell className="font-semibold text-ink">{area.name}</TableCell>
                    <TableCell>{area.branches}</TableCell>
                    <TableCell className="text-right tabular font-semibold text-ink">
                      {area.revenue}
                    </TableCell>
                    <TableCell className="text-right tabular">{area.foodCost}</TableCell>
                    <TableCell>
                      <Badge variant={statusVariant(area.status)}>{area.status}</Badge>
                    </TableCell>
                    <TableCell className="text-right">
                      <Button size="sm" variant="ghost" onClick={() => drillArea(area.name)}>
                        Lihat area <ChevronRight className="h-3.5 w-3.5" />
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
          {level === "Area" && (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Cabang</TableHead>
                  <TableHead>Area</TableHead>
                  <TableHead className="text-right">Omzet</TableHead>
                  <TableHead className="text-right">Pertumbuhan</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead className="text-right">Drill-down</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {visibleBranches
                  .filter((branch) => !selectedArea || branch.area === selectedArea)
                  .map((branch) => (
                    <TableRow key={branch.name}>
                      <TableCell className="font-semibold text-ink">{branch.name}</TableCell>
                      <TableCell>{branch.area}</TableCell>
                      <TableCell className="text-right tabular font-semibold text-ink">
                        {branch.revenue}
                      </TableCell>
                      <TableCell className="text-right tabular text-success-ink">
                        {branch.growth}
                      </TableCell>
                      <TableCell>
                        <Badge variant={statusVariant(branch.status)}>{branch.status}</Badge>
                      </TableCell>
                      <TableCell className="text-right">
                        <Button size="sm" variant="ghost" onClick={() => drillBranch(branch.name)}>
                          Lihat cabang <ChevronRight className="h-3.5 w-3.5" />
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
              </TableBody>
            </Table>
          )}
          {level === "Cabang" && (
            <div>
              <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
                <div>
                  <p className="font-semibold text-ink">{selectedBranch} · snapshot harian</p>
                  <p className="text-xs text-muted">Klik tanggal untuk melihat transaksi.</p>
                </div>
                <Button size="sm" variant="secondary" onClick={drillDaily}>
                  Buka data harian
                </Button>
              </div>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Indikator</TableHead>
                    <TableHead className="text-right">Nilai</TableHead>
                    <TableHead>Status</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  <TableRow>
                    <TableCell>Omzet bulan ini</TableCell>
                    <TableCell className="text-right tabular font-semibold text-ink">
                      Rp 1,04 M
                    </TableCell>
                    <TableCell>
                      <Badge variant="success">Sehat</Badge>
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell>Food cost</TableCell>
                    <TableCell className="text-right tabular font-semibold text-ink">
                      31,8%
                    </TableCell>
                    <TableCell>
                      <Badge variant="success">Dalam target</Badge>
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell>Transaksi</TableCell>
                    <TableCell className="text-right tabular font-semibold text-ink">
                      6.820
                    </TableCell>
                    <TableCell>
                      <Badge variant="success">Stabil</Badge>
                    </TableCell>
                  </TableRow>
                </TableBody>
              </Table>
            </div>
          )}
          {level === "Harian" && (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Tanggal</TableHead>
                  <TableHead className="text-right">Omzet</TableHead>
                  <TableHead className="text-right">Transaksi</TableHead>
                  <TableHead className="text-right">AOV</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead className="text-right">Drill-down</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {DAILY.map((row) => (
                  <TableRow key={row.date}>
                    <TableCell className="font-semibold text-ink">{row.date}</TableCell>
                    <TableCell className="text-right tabular">{row.revenue}</TableCell>
                    <TableCell className="text-right tabular">{row.transactions}</TableCell>
                    <TableCell className="text-right tabular">{row.average}</TableCell>
                    <TableCell>
                      <Badge variant={statusVariant(row.status)}>{row.status}</Badge>
                    </TableCell>
                    <TableCell className="text-right">
                      <Button size="sm" variant="ghost" onClick={drillTransactions}>
                        Transaksi <ChevronRight className="h-3.5 w-3.5" />
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
          {level === "Transaksi" && (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>ID transaksi</TableHead>
                  <TableHead>Waktu</TableHead>
                  <TableHead>Cabang</TableHead>
                  <TableHead>Channel</TableHead>
                  <TableHead className="text-right">Nilai</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {TRANSACTIONS.map((row) => (
                  <TableRow key={row.id}>
                    <TableCell className="font-mono text-xs font-semibold text-ink">
                      {row.id}
                    </TableCell>
                    <TableCell>{row.time}</TableCell>
                    <TableCell>{row.branch}</TableCell>
                    <TableCell>{row.channel}</TableCell>
                    <TableCell className="text-right tabular font-semibold text-ink">
                      {row.amount}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
      <div className="grid gap-5 xl:grid-cols-[1.1fr_.9fr]">
        <Card>
          <CardHeader>
            <div>
              <CardTitle>Ranking cabang</CardTitle>
              <p className="mt-1 text-xs text-muted">
                Status berdasarkan ambang food cost dan pertumbuhan.
              </p>
            </div>
            <Map className="h-5 w-5 text-muted" />
          </CardHeader>
          <CardContent className="space-y-3">
            {visibleBranches.map((branch, index) => (
              <div
                key={branch.name}
                className="flex flex-wrap items-center gap-3 rounded-card border border-border p-3"
              >
                <span className="grid h-8 w-8 place-items-center rounded-full bg-surface-2 text-sm font-bold text-ink">
                  #{index + 1}
                </span>
                <div className="min-w-0 flex-1">
                  <p className="font-semibold text-ink">{branch.name}</p>
                  <p className="text-xs text-muted">
                    {branch.area} · {branch.revenue} · food cost {branch.foodCost}
                  </p>
                </div>
                <Badge variant={statusVariant(branch.status)}>{branch.status}</Badge>
              </div>
            ))}
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <div>
              <CardTitle>Peringatan eksekutif</CardTitle>
              <p className="mt-1 text-xs text-muted">Sinyal yang perlu perhatian pimpinan.</p>
            </div>
            <FileWarning className="h-5 w-5 text-muted" />
          </CardHeader>
          <CardContent className="space-y-1">
            <Alert
              title="Cabang Dago food cost naik"
              detail="33,4% · melewati target 33%"
              tone="danger"
            />
            <Alert
              title="Penjualan turun beruntun di Tebet"
              detail="3 hari berturut-turut di bawah target"
              tone="warning"
            />
            <Alert
              title="Sinkronisasi EIS selesai"
              detail="Semua snapshot tersedia"
              tone="success"
            />
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function Metric({
  label,
  value,
  hint,
  icon: Icon,
  variant,
}: {
  label: string;
  value: string;
  hint: string;
  icon: typeof Wallet;
  variant: "brand" | "success" | "warning" | "neutral";
}) {
  const iconClass =
    variant === "success"
      ? "bg-success-soft text-success-ink"
      : variant === "warning"
        ? "bg-warning-soft text-warning-ink"
        : variant === "brand"
          ? "bg-brand-soft text-brand"
          : "bg-surface-2 text-muted";
  return (
    <Card className="h-full">
      <CardContent className="flex min-h-[92px] min-w-0 items-start gap-1.5 px-2 py-3 sm:p-3">
        <span className={`grid h-8 w-8 shrink-0 place-items-center rounded-control ${iconClass}`}>
          <Icon className="h-4 w-4" />
        </span>
        <div className="min-w-0 flex-1">
          <p className="text-[11px] text-muted sm:text-xs">{label}</p>
          <p className="mt-1 whitespace-nowrap font-display text-sm font-bold tabular text-ink sm:text-base">
            {value}
          </p>
          <p className="mt-1 whitespace-nowrap text-[10px] leading-4 text-muted-2 sm:text-xs">
            {hint}
          </p>
        </div>
      </CardContent>
    </Card>
  );
}

function DrillStep({
  label,
  active,
  disabled,
  onClick,
}: {
  label: string;
  active: boolean;
  disabled?: boolean;
  onClick: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      className={`rounded-control border px-3 py-2 font-semibold transition-colors ${
        active
          ? "border-brand bg-brand-soft text-brand"
          : "border-border bg-surface text-muted hover:border-brand/50 hover:text-ink"
      } disabled:cursor-not-allowed disabled:opacity-50`}
    >
      {label}
    </button>
  );
}

function ProgressRow({
  label,
  value,
  width,
  color,
}: {
  label: string;
  value: string;
  width: string;
  color: string;
}) {
  return (
    <div>
      <div className="flex justify-between gap-3 text-sm">
        <span className="font-semibold text-ink">{label}</span>
        <span className="tabular text-muted">{value}</span>
      </div>
      <div className="mt-2 h-2 overflow-hidden rounded-pill bg-surface-2">
        <div className={`h-full rounded-pill ${color}`} style={{ width }} />
      </div>
    </div>
  );
}

function Alert({
  title,
  detail,
  tone,
}: {
  title: string;
  detail: string;
  tone: "danger" | "warning" | "success";
}) {
  const Icon = tone === "danger" ? AlertTriangle : tone === "warning" ? FileWarning : CheckCircle2;
  return (
    <div className="flex gap-3 border-b border-border py-3 last:border-0">
      <Icon
        className={`mt-0.5 h-4 w-4 shrink-0 ${tone === "danger" ? "text-danger-ink" : tone === "warning" ? "text-warning-ink" : "text-success-ink"}`}
      />
      <div>
        <p className="text-sm font-semibold text-ink">{title}</p>
        <p className="mt-1 text-xs text-muted">{detail}</p>
      </div>
    </div>
  );
}

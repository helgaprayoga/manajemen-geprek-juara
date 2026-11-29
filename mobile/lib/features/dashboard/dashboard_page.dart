import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../core/theme.dart';
import '../../data/auth_controller.dart';
import '../../data/auth_repository.dart';
import '../../models/branch.dart';
import '../../models/health_status.dart';

final healthProvider = FutureProvider<HealthStatus>((ref) {
  return ref.watch(authRepositoryProvider).health();
});

final branchesProvider = FutureProvider<List<Branch>>((ref) {
  return ref.watch(authRepositoryProvider).branches();
});

class DashboardPage extends ConsumerWidget {
  const DashboardPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final auth = ref.watch(authControllerProvider);
    final firstName = auth.user?.fullName.split(' ').first ?? 'Tim';
    final theme = Theme.of(context);

    return RefreshIndicator(
      color: AppColors.brand,
      onRefresh: () async {
        ref.invalidate(healthProvider);
        ref.invalidate(branchesProvider);
        await Future.wait([
          ref.read(healthProvider.future),
          ref.read(branchesProvider.future),
        ]);
      },
      child: ListView(
        physics: const AlwaysScrollableScrollPhysics(),
        padding: const EdgeInsets.all(16),
        children: [
          const Text(
            'RINGKASAN',
            style: TextStyle(
              fontSize: 9,
              letterSpacing: 1.8,
              fontWeight: FontWeight.w700,
              color: AppColors.muted,
            ),
          ),
          const SizedBox(height: 4),
          Text(
            'Selamat datang, $firstName',
            style: theme.textTheme.headlineMedium,
          ),
          const SizedBox(height: 4),
          const Text(
            'Pantau performa cabang dan sinyal operasional hari ini.',
            style: TextStyle(fontSize: 13, color: AppColors.muted),
          ),
          const SizedBox(height: 8),
          Row(
            children: [
              Container(
                width: 7,
                height: 7,
                decoration: const BoxDecoration(
                  color: AppColors.success,
                  shape: BoxShape.circle,
                ),
              ),
              const SizedBox(width: 6),
              Text(
                'Data per ${_formatDate(DateTime.now())}',
                style: const TextStyle(fontSize: 11, color: AppColors.muted),
              ),
            ],
          ),
          const SizedBox(height: 16),
          LayoutBuilder(
            builder: (context, constraints) {
              final columns = constraints.maxWidth >= 900 ? 4 : 2;
              const spacing = 12.0;
              final width =
                  (constraints.maxWidth - spacing * (columns - 1)) / columns;
              return Wrap(
                spacing: spacing,
                runSpacing: spacing,
                children: [
                  for (final kpi in _kpis)
                    SizedBox(
                      width: width,
                      child: _KpiCard(kpi: kpi),
                    ),
                ],
              );
            },
          ),
          const SizedBox(height: 16),
          const _ChartCard(),
          const SizedBox(height: 16),
          const _AlertsCard(),
          const SizedBox(height: 16),
          const _BranchCard(),
          const SizedBox(height: 16),
          const _StatusCard(),
          const SizedBox(height: 8),
        ],
      ),
    );
  }
}

String _formatDate(DateTime date) {
  const months = [
    'Januari',
    'Februari',
    'Maret',
    'April',
    'Mei',
    'Juni',
    'Juli',
    'Agustus',
    'September',
    'Oktober',
    'November',
    'Desember',
  ];
  return '${date.day} ${months[date.month - 1]} ${date.year}';
}

class _Kpi {
  const _Kpi(
    this.label,
    this.value,
    this.delta,
    this.hint,
    this.positive,
    this.icon,
  );

  final String label;
  final String value;
  final String delta;
  final String hint;
  final bool positive;
  final IconData icon;
}

const _kpis = [
  _Kpi(
    'Omzet bulan ini',
    'Rp 2,84 M',
    '+12,4%',
    'vs bulan lalu',
    true,
    Icons.account_balance_wallet_outlined,
  ),
  _Kpi(
    'Laba kotor',
    'Rp 612 jt',
    '+8,1%',
    'margin 21,5%',
    true,
    Icons.trending_up,
  ),
  _Kpi(
    'Food cost',
    '31,8%',
    '-0,6%',
    'target ≤ 33%',
    true,
    Icons.inventory_2_outlined,
  ),
  _Kpi(
    'Transaksi',
    '18.420',
    '+5,2%',
    'rata-rata Rp 154 rb',
    true,
    Icons.receipt_long_outlined,
  ),
];

class _KpiCard extends StatelessWidget {
  const _KpiCard({required this.kpi});

  final _Kpi kpi;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: AppColors.surface,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: AppColors.border),
        boxShadow: const [
          BoxShadow(
            color: Color(0x0A101014),
            blurRadius: 2,
            offset: Offset(0, 1),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: Text(
                  kpi.label,
                  style: const TextStyle(fontSize: 11, color: AppColors.muted),
                ),
              ),
              Container(
                width: 32,
                height: 32,
                decoration: BoxDecoration(
                  color: AppColors.surface2,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Icon(kpi.icon, size: 17, color: AppColors.ink2),
              ),
            ],
          ),
          const SizedBox(height: 12),
          Text(
            kpi.value,
            style: GoogleFonts.sora(
              fontSize: 22,
              fontWeight: FontWeight.w700,
              color: AppColors.ink,
            ),
          ),
          const SizedBox(height: 6),
          Row(
            children: [
              Icon(
                kpi.positive ? Icons.arrow_upward : Icons.arrow_downward,
                size: 13,
                color: AppColors.success,
              ),
              const SizedBox(width: 2),
              Text(
                kpi.delta,
                style: const TextStyle(
                  fontSize: 11,
                  fontWeight: FontWeight.w700,
                  color: AppColors.success,
                ),
              ),
              const SizedBox(width: 6),
              Expanded(
                child: Text(
                  kpi.hint,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(fontSize: 10, color: AppColors.muted),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class _ChartCard extends StatelessWidget {
  const _ChartCard();

  static const _months = [
    ('Jan', 1820),
    ('Feb', 1950),
    ('Mar', 2110),
    ('Apr', 2050),
    ('Mei', 2280),
    ('Jun', 2410),
    ('Jul', 2350),
    ('Agu', 2520),
    ('Sep', 2610),
    ('Okt', 2700),
    ('Nov', 2840),
    ('Des', 0),
  ];

  @override
  Widget build(BuildContext context) {
    const maxValue = 2840.0;
    return _SectionCard(
      title: 'Omzet bulanan',
      subtitle: '12 bulan terakhir, dalam juta rupiah',
      trailing: const _Pill(
        '2026',
        background: AppColors.brandSoft,
        foreground: AppColors.brand,
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          SizedBox(
            height: 180,
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                for (final month in _months)
                  Expanded(
                    child: Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 3),
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.end,
                        children: [
                          Container(
                            height: (month.$2 / maxValue) * 145,
                            decoration: const BoxDecoration(
                              color: AppColors.brand,
                              borderRadius: BorderRadius.vertical(
                                top: Radius.circular(4),
                              ),
                            ),
                          ),
                          const SizedBox(height: 6),
                          Text(
                            month.$1,
                            style: const TextStyle(
                              fontSize: 9,
                              color: AppColors.muted,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
              ],
            ),
          ),
          const SizedBox(height: 10),
          Row(
            children: [
              Container(
                width: 8,
                height: 8,
                decoration: const BoxDecoration(
                  color: AppColors.brand,
                  shape: BoxShape.circle,
                ),
              ),
              const SizedBox(width: 6),
              const Text(
                'Omzet',
                style: TextStyle(fontSize: 11, color: AppColors.muted),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class _Alert {
  const _Alert(
    this.title,
    this.detail,
    this.icon,
    this.background,
    this.foreground,
  );

  final String title;
  final String detail;
  final IconData icon;
  final Color background;
  final Color foreground;
}

const _alerts = [
  _Alert(
    'Stok ayam fillet di bawah minimum',
    'Gudang Pusat · sisa 42 kg dari minimum 80 kg',
    Icons.error_outline,
    AppColors.dangerSoft,
    AppColors.danger,
  ),
  _Alert(
    '3 pengajuan pembelian menunggu approval',
    'Procurement · total Rp 48,2 jt',
    Icons.fact_check_outlined,
    AppColors.warningSoft,
    Color(0xFF92400E),
  ),
  _Alert(
    'Sinkronisasi EIS selesai',
    'Snapshot terakhir 2 menit lalu · 7 database',
    Icons.check_circle_outline,
    AppColors.successSoft,
    AppColors.success,
  ),
];

class _AlertsCard extends StatelessWidget {
  const _AlertsCard();

  @override
  Widget build(BuildContext context) {
    return _SectionCard(
      title: 'Sinyal operasional',
      trailing: const _Pill(
        '3 baru',
        background: AppColors.warningSoft,
        foreground: Color(0xFF92400E),
      ),
      child: Column(
        children: [
          for (var index = 0; index < _alerts.length; index++) ...[
            if (index > 0) const Divider(height: 20),
            _AlertRow(alert: _alerts[index]),
          ],
        ],
      ),
    );
  }
}

class _AlertRow extends StatelessWidget {
  const _AlertRow({required this.alert});

  final _Alert alert;

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          width: 34,
          height: 34,
          decoration: BoxDecoration(
            color: alert.background,
            shape: BoxShape.circle,
          ),
          child: Icon(alert.icon, size: 18, color: alert.foreground),
        ),
        const SizedBox(width: 10),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                alert.title,
                style: const TextStyle(
                  fontSize: 13,
                  fontWeight: FontWeight.w700,
                  color: AppColors.ink,
                  height: 1.3,
                ),
              ),
              const SizedBox(height: 2),
              Text(
                alert.detail,
                style: const TextStyle(
                  fontSize: 11,
                  color: AppColors.muted,
                  height: 1.4,
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

const _branchMetrics = {
  'KMG': ('Rp 1,12 M', '7.240', '31,2%', true),
  'TBT': ('Rp 980 jt', '6.180', '32,4%', true),
  'DGO': ('Rp 742 jt', '5.000', '34,1%', false),
};

class _BranchCard extends ConsumerWidget {
  const _BranchCard();

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final branches = ref.watch(branchesProvider);
    return _SectionCard(
      title: 'Performa cabang',
      trailing: branches.when(
        data: (data) => _Pill(
          '${data.length} cabang',
          background: AppColors.surface2,
          foreground: AppColors.ink2,
        ),
        loading: () => const SizedBox.shrink(),
        error: (_, _) => const SizedBox.shrink(),
      ),
      child: branches.when(
        loading: () => const Padding(
          padding: EdgeInsets.symmetric(vertical: 20),
          child: Center(child: CircularProgressIndicator()),
        ),
        error: (error, _) => Text(
          'Gagal memuat cabang: $error',
          style: const TextStyle(fontSize: 12, color: AppColors.muted),
        ),
        data: (data) {
          if (data.isEmpty) {
            return const Text(
              'Tidak ada cabang dalam cakupan akses.',
              style: TextStyle(fontSize: 12, color: AppColors.muted),
            );
          }
          return Column(
            children: [
              for (var index = 0; index < data.length; index++) ...[
                if (index > 0) const Divider(height: 20),
                _BranchRow(branch: data[index]),
              ],
            ],
          );
        },
      ),
    );
  }
}

class _BranchRow extends StatelessWidget {
  const _BranchRow({required this.branch});

  final Branch branch;

  @override
  Widget build(BuildContext context) {
    final metric = _branchMetrics[branch.code];
    final healthy = metric?.$4 ?? false;

    return Row(
      children: [
        Container(
          width: 40,
          height: 40,
          alignment: Alignment.center,
          decoration: BoxDecoration(
            color: AppColors.brandSoft,
            borderRadius: BorderRadius.circular(10),
          ),
          child: Text(
            branch.code,
            style: GoogleFonts.manrope(
              fontSize: 10,
              fontWeight: FontWeight.w800,
              color: AppColors.brand,
            ),
          ),
        ),
        const SizedBox(width: 10),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                branch.name,
                style: const TextStyle(
                  fontSize: 13,
                  fontWeight: FontWeight.w700,
                  color: AppColors.ink,
                ),
              ),
              Text(
                'Omzet ${metric?.$1 ?? '—'} · ${metric?.$2 ?? '—'} transaksi · food cost ${metric?.$3 ?? '—'}',
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(fontSize: 10, color: AppColors.muted),
              ),
            ],
          ),
        ),
        const SizedBox(width: 8),
        _Pill(
          healthy ? 'Sehat' : 'Perhatian',
          background: healthy ? AppColors.successSoft : AppColors.warningSoft,
          foreground: healthy ? AppColors.success : const Color(0xFF92400E),
        ),
      ],
    );
  }
}

class _StatusCard extends ConsumerWidget {
  const _StatusCard();

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final health = ref.watch(healthProvider);
    return _SectionCard(
      title: 'Status sistem',
      trailing: health.when(
        data: (data) => _Pill(
          data.isOk ? 'Normal' : 'Terganggu',
          background: data.isOk ? AppColors.successSoft : AppColors.warningSoft,
          foreground: data.isOk ? AppColors.success : const Color(0xFF92400E),
        ),
        loading: () => const SizedBox.shrink(),
        error: (_, _) => const _Pill(
          'Gagal',
          background: AppColors.dangerSoft,
          foreground: AppColors.danger,
        ),
      ),
      child: health.when(
        loading: () => const Padding(
          padding: EdgeInsets.symmetric(vertical: 20),
          child: Center(child: CircularProgressIndicator()),
        ),
        error: (error, _) => Text(
          'Gagal memuat status: $error',
          style: const TextStyle(fontSize: 12, color: AppColors.muted),
        ),
        data: (data) {
          final entries = data.databases.entries.toList();
          return Column(
            children: [
              for (var index = 0; index < entries.length; index++) ...[
                if (index > 0) const SizedBox(height: 10),
                Row(
                  children: [
                    Container(
                      width: 8,
                      height: 8,
                      decoration: BoxDecoration(
                        color: entries[index].value == 'ok'
                            ? AppColors.success
                            : AppColors.danger,
                        shape: BoxShape.circle,
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        entries[index].key.toUpperCase(),
                        style: const TextStyle(
                          fontSize: 12,
                          fontWeight: FontWeight.w600,
                          color: AppColors.ink2,
                        ),
                      ),
                    ),
                    Text(
                      entries[index].value == 'ok'
                          ? 'Terhubung'
                          : entries[index].value,
                      style: const TextStyle(
                        fontSize: 11,
                        color: AppColors.muted,
                      ),
                    ),
                  ],
                ),
              ],
              const SizedBox(height: 12),
              const Divider(),
              const SizedBox(height: 8),
              const Text(
                'Health check otomatis tiap 60 detik.',
                style: TextStyle(fontSize: 10, color: AppColors.muted),
              ),
            ],
          );
        },
      ),
    );
  }
}

class _SectionCard extends StatelessWidget {
  const _SectionCard({
    required this.title,
    this.subtitle,
    this.trailing,
    required this.child,
  });

  final String title;
  final String? subtitle;
  final Widget? trailing;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.surface,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: AppColors.border),
        boxShadow: const [
          BoxShadow(
            color: Color(0x0A101014),
            blurRadius: 2,
            offset: Offset(0, 1),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      title,
                      style: GoogleFonts.sora(
                        fontSize: 15,
                        fontWeight: FontWeight.w700,
                        color: AppColors.ink,
                      ),
                    ),
                    if (subtitle != null) ...[
                      const SizedBox(height: 2),
                      Text(
                        subtitle!,
                        style: const TextStyle(
                          fontSize: 10,
                          color: AppColors.muted,
                        ),
                      ),
                    ],
                  ],
                ),
              ),
              ?trailing,
            ],
          ),
          const SizedBox(height: 14),
          child,
        ],
      ),
    );
  }
}

class _Pill extends StatelessWidget {
  const _Pill(this.label, {required this.background, required this.foreground});

  final String label;
  final Color background;
  final Color foreground;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: background,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Text(
        label,
        style: TextStyle(
          fontSize: 10,
          fontWeight: FontWeight.w700,
          color: foreground,
        ),
      ),
    );
  }
}

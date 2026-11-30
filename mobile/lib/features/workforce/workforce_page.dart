import 'package:flutter/material.dart';

import '../../core/format.dart';
import '../../core/theme.dart';

class _Announcement {
  const _Announcement({
    required this.title,
    required this.body,
    required this.date,
  });

  final String title;
  final String body;
  final String date;
}

class _Shift {
  const _Shift(this.day, this.date, this.time, this.branch);

  final String day;
  final String date;
  final String time;
  final String branch;
}

class _LeaveRequest {
  const _LeaveRequest({
    required this.start,
    required this.end,
    required this.reason,
    required this.status,
  });

  final String start;
  final String end;
  final String reason;
  final String status;
}

const _shifts = [
  _Shift('Senin', '30 Nov', '08.00 - 16.00', 'Cabang Kemang'),
  _Shift('Selasa', '1 Des', '08.00 - 16.00', 'Cabang Kemang'),
  _Shift('Rabu', '2 Des', '12.00 - 20.00', 'Cabang Kemang'),
  _Shift('Kamis', '3 Des', 'Libur', '-'),
  _Shift('Jumat', '4 Des', '08.00 - 16.00', 'Cabang Kemang'),
];

const _announcements = [
  _Announcement(
    title: 'Menu baru: Ayam Geprek Keju',
    body:
        'Mulai 1 Desember, semua cabang wajib menawarkan Ayam Geprek Keju. Pastikan bahan keju sudah tersedia sebelum shift dimulai.',
    date: '29 Nov 2026',
  ),
  _Announcement(
    title: 'Pengecekan stok mingguan',
    body:
        'Staf gudang cabang akan melakukan opname setiap Senin pukul 07.00. Kasir diminta menutup shift malam sebelum pukul 22.00.',
    date: '27 Nov 2026',
  ),
  _Announcement(
    title: 'Prosedur void diperbarui',
    body:
        'Void dan refund kini memerlukan approval Store Manager. Ajukan dari menu Transaksi dan cantumkan alasan yang jelas.',
    date: '25 Nov 2026',
  ),
];

class WorkforcePage extends StatefulWidget {
  const WorkforcePage({super.key});

  @override
  State<WorkforcePage> createState() => _WorkforcePageState();
}

class _WorkforcePageState extends State<WorkforcePage> {
  DateTime? _checkInAt;
  DateTime? _checkOutAt;
  final Set<int> _readAnnouncements = {};
  final List<_LeaveRequest> _leaves = [
    const _LeaveRequest(
      start: '15 Des 2026',
      end: '16 Des 2026',
      reason: 'Keperluan keluarga',
      status: 'Menunggu approval',
    ),
  ];

  bool get _checkedIn => _checkInAt != null;
  bool get _checkedOut => _checkOutAt != null;

  @override
  Widget build(BuildContext context) {
    return DefaultTabController(
      length: 3,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Shift & Absensi'),
          bottom: TabBar(
            tabs: [
              const Tab(text: 'Shift'),
              Tab(
                text:
                    'Pengumuman${_readAnnouncements.length == _announcements.length ? '' : ' •'}',
              ),
              const Tab(text: 'Cuti'),
            ],
          ),
        ),
        body: TabBarView(
          children: [_shiftTab(), _announcementTab(), _leaveTab()],
        ),
      ),
    );
  }

  Widget _shiftTab() {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        _sectionCard(
          title: 'Absensi hari ini',
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              _attendanceRow(
                'Masuk',
                _checkInAt == null ? 'Belum absen' : formatTime(_checkInAt!),
              ),
              const SizedBox(height: 6),
              _attendanceRow(
                'Pulang',
                _checkOutAt == null ? 'Belum absen' : formatTime(_checkOutAt!),
              ),
              const SizedBox(height: 12),
              FilledButton.icon(
                onPressed: !_checkedIn
                    ? () {
                        setState(() => _checkInAt = DateTime.now());
                        _notify('Absen masuk tercatat.');
                      }
                    : !_checkedOut
                    ? () {
                        setState(() => _checkOutAt = DateTime.now());
                        _notify('Absen pulang tercatat.');
                      }
                    : null,
                icon: Icon(
                  !_checkedIn
                      ? Icons.login
                      : !_checkedOut
                      ? Icons.logout
                      : Icons.check_circle_outline,
                ),
                label: Text(
                  !_checkedIn
                      ? 'Absen masuk'
                      : !_checkedOut
                      ? 'Absen pulang'
                      : 'Absensi selesai',
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 12),
        _sectionCard(
          title: 'Jadwal shift saya',
          child: Column(
            children: [
              for (var index = 0; index < _shifts.length; index++) ...[
                if (index > 0) const Divider(height: 18),
                _shiftRow(_shifts[index]),
              ],
            ],
          ),
        ),
      ],
    );
  }

  Widget _announcementTab() {
    return ListView.separated(
      padding: const EdgeInsets.all(16),
      itemCount: _announcements.length,
      separatorBuilder: (_, _) => const SizedBox(height: 10),
      itemBuilder: (context, index) {
        final item = _announcements[index];
        final read = _readAnnouncements.contains(index);
        return InkWell(
          borderRadius: BorderRadius.circular(14),
          onTap: () => setState(() => _readAnnouncements.add(index)),
          child: Container(
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: read ? AppColors.surface : AppColors.brandSoft,
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: AppColors.border),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Icon(
                      read
                          ? Icons.mark_email_read_outlined
                          : Icons.mark_email_unread_outlined,
                      size: 18,
                      color: read ? AppColors.muted : AppColors.brand,
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        item.title,
                        style: const TextStyle(fontWeight: FontWeight.w700),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 6),
                Text(
                  item.body,
                  style: const TextStyle(
                    fontSize: 12,
                    color: AppColors.ink2,
                    height: 1.4,
                  ),
                ),
                const SizedBox(height: 6),
                Text(
                  item.date,
                  style: const TextStyle(fontSize: 10, color: AppColors.muted),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _leaveTab() {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        _sectionCard(
          title: 'Ajukan cuti',
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Text(
                'Store Manager akan menerima pengajuan dan memberi status persetujuan.',
                style: TextStyle(fontSize: 11, color: AppColors.muted),
              ),
              const SizedBox(height: 12),
              FilledButton.icon(
                onPressed: _leaveDialog,
                icon: const Icon(Icons.event_busy_outlined),
                label: const Text('Buat pengajuan cuti'),
              ),
            ],
          ),
        ),
        const SizedBox(height: 12),
        _sectionCard(
          title: 'Riwayat pengajuan',
          child: Column(
            children: [
              for (var index = 0; index < _leaves.length; index++) ...[
                if (index > 0) const Divider(height: 18),
                _leaveRow(_leaves[index]),
              ],
            ],
          ),
        ),
      ],
    );
  }

  Widget _sectionCard({required String title, required Widget child}) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.surface,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: AppColors.border),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            title,
            style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 14),
          ),
          const SizedBox(height: 12),
          child,
        ],
      ),
    );
  }

  Widget _attendanceRow(String label, String value) {
    return Row(
      children: [
        Expanded(child: Text(label, style: const TextStyle(fontSize: 12))),
        Text(
          value,
          style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 12),
        ),
      ],
    );
  }

  Widget _shiftRow(_Shift shift) {
    final off = shift.time == 'Libur';
    return Row(
      children: [
        SizedBox(
          width: 64,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                shift.day,
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
              Text(
                shift.date,
                style: const TextStyle(fontSize: 10, color: AppColors.muted),
              ),
            ],
          ),
        ),
        Expanded(
          child: Text(
            '${shift.time} · ${shift.branch}',
            style: TextStyle(
              fontSize: 12,
              color: off ? AppColors.muted : AppColors.ink2,
            ),
          ),
        ),
        if (off)
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
            decoration: BoxDecoration(
              color: AppColors.surface2,
              borderRadius: BorderRadius.circular(999),
            ),
            child: const Text(
              'Libur',
              style: TextStyle(fontSize: 10, color: AppColors.muted),
            ),
          ),
      ],
    );
  }

  Widget _leaveRow(_LeaveRequest leave) {
    final pending = leave.status == 'Menunggu approval';
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Expanded(
              child: Text(
                '${leave.start} - ${leave.end}',
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
            ),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
              decoration: BoxDecoration(
                color: pending ? AppColors.warningSoft : AppColors.successSoft,
                borderRadius: BorderRadius.circular(999),
              ),
              child: Text(
                leave.status,
                style: TextStyle(
                  fontSize: 10,
                  fontWeight: FontWeight.w700,
                  color: pending ? const Color(0xFF92400E) : AppColors.success,
                ),
              ),
            ),
          ],
        ),
        const SizedBox(height: 2),
        Text(
          leave.reason,
          style: const TextStyle(fontSize: 11, color: AppColors.muted),
        ),
      ],
    );
  }

  Future<void> _leaveDialog() async {
    final start = TextEditingController();
    final end = TextEditingController();
    final reason = TextEditingController();
    final submitted = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Pengajuan cuti'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: start,
              decoration: const InputDecoration(
                labelText: 'Tanggal mulai',
                hintText: 'Contoh: 20 Des 2026',
              ),
            ),
            const SizedBox(height: 10),
            TextField(
              controller: end,
              decoration: const InputDecoration(
                labelText: 'Tanggal selesai',
                hintText: 'Contoh: 21 Des 2026',
              ),
            ),
            const SizedBox(height: 10),
            TextField(
              controller: reason,
              maxLines: 2,
              decoration: const InputDecoration(labelText: 'Alasan'),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Batal'),
          ),
          FilledButton(
            onPressed: () {
              if (start.text.trim().isEmpty ||
                  end.text.trim().isEmpty ||
                  reason.text.trim().isEmpty) {
                return;
              }
              Navigator.pop(context, true);
            },
            child: const Text('Kirim'),
          ),
        ],
      ),
    );
    if (submitted == true) {
      setState(() {
        _leaves.insert(
          0,
          _LeaveRequest(
            start: start.text.trim(),
            end: end.text.trim(),
            reason: reason.text.trim(),
            status: 'Menunggu approval',
          ),
        );
      });
      _notify('Pengajuan cuti terkirim.');
    }
    start.dispose();
    end.dispose();
    reason.dispose();
  }

  void _notify(String message) {
    ScaffoldMessenger.of(
      context,
    ).showSnackBar(SnackBar(content: Text(message)));
  }
}

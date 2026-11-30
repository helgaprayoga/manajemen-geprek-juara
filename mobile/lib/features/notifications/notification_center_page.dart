import 'package:flutter/material.dart';

import '../../core/theme.dart';

class _NotificationItem {
  const _NotificationItem({
    required this.title,
    required this.body,
    required this.time,
    required this.icon,
    required this.color,
  });

  final String title;
  final String body;
  final String time;
  final IconData icon;
  final Color color;
}

const _notifications = [
  _NotificationItem(
    title: 'Menu baru tersedia',
    body: 'Ayam Geprek Keju mulai dijual di semua cabang pada 1 Desember.',
    time: '10 menit lalu',
    icon: Icons.restaurant_menu_outlined,
    color: AppColors.brand,
  ),
  _NotificationItem(
    title: 'Jadwal shift diperbarui',
    body:
        'Jadwal shift kamu untuk minggu ini sudah diperbarui oleh Store Manager.',
    time: '2 jam lalu',
    icon: Icons.event_note_outlined,
    color: AppColors.warning,
  ),
  _NotificationItem(
    title: 'Pengecekan stok mingguan',
    body: 'Opname stok cabang akan dilakukan Senin pukul 07.00.',
    time: 'Kemarin',
    icon: Icons.inventory_2_outlined,
    color: AppColors.success,
  ),
  _NotificationItem(
    title: 'Prosedur void diperbarui',
    body: 'Void dan refund kini memerlukan approval Store Manager.',
    time: '27 Nov 2026',
    icon: Icons.info_outline,
    color: AppColors.muted,
  ),
];

class NotificationCenterPage extends StatefulWidget {
  const NotificationCenterPage({super.key});

  @override
  State<NotificationCenterPage> createState() => _NotificationCenterPageState();
}

class _NotificationCenterPageState extends State<NotificationCenterPage> {
  final Set<int> _read = {2, 3};

  @override
  Widget build(BuildContext context) {
    final unreadCount = _notifications.length - _read.length;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Notifikasi'),
        actions: [
          if (unreadCount > 0)
            TextButton(
              onPressed: () => setState(
                () => _read.addAll(
                  List<int>.generate(_notifications.length, (index) => index),
                ),
              ),
              child: const Text('Tandai dibaca'),
            ),
        ],
      ),
      body: _notifications.isEmpty
          ? const Center(child: Text('Belum ada notifikasi.'))
          : ListView.separated(
              padding: const EdgeInsets.all(16),
              itemCount: _notifications.length,
              separatorBuilder: (_, _) => const SizedBox(height: 10),
              itemBuilder: (context, index) {
                final item = _notifications[index];
                final read = _read.contains(index);
                return InkWell(
                  borderRadius: BorderRadius.circular(14),
                  onTap: () => setState(() => _read.add(index)),
                  child: Container(
                    padding: const EdgeInsets.all(14),
                    decoration: BoxDecoration(
                      color: read ? AppColors.surface : AppColors.brandSoft,
                      borderRadius: BorderRadius.circular(14),
                      border: Border.all(color: AppColors.border),
                    ),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Container(
                          width: 40,
                          height: 40,
                          decoration: BoxDecoration(
                            color: read ? AppColors.surface2 : Colors.white,
                            borderRadius: BorderRadius.circular(11),
                          ),
                          child: Icon(item.icon, color: item.color, size: 20),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Row(
                                children: [
                                  Expanded(
                                    child: Text(
                                      item.title,
                                      style: const TextStyle(
                                        fontWeight: FontWeight.w700,
                                      ),
                                    ),
                                  ),
                                  if (!read)
                                    Container(
                                      width: 7,
                                      height: 7,
                                      decoration: const BoxDecoration(
                                        color: AppColors.brand,
                                        shape: BoxShape.circle,
                                      ),
                                    ),
                                ],
                              ),
                              const SizedBox(height: 4),
                              Text(
                                item.body,
                                style: const TextStyle(
                                  color: AppColors.ink2,
                                  fontSize: 12,
                                  height: 1.4,
                                ),
                              ),
                              const SizedBox(height: 6),
                              Text(
                                item.time,
                                style: const TextStyle(
                                  fontSize: 10,
                                  color: AppColors.muted,
                                ),
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
                );
              },
            ),
    );
  }
}

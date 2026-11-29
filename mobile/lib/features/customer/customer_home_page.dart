import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/theme.dart';
import '../../data/auth_controller.dart';

class CustomerHomePage extends ConsumerWidget {
  const CustomerHomePage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(authControllerProvider).user;
    return Scaffold(
      appBar: AppBar(
        title: const Text('Pesan makanan'),
        actions: [
          IconButton(
            tooltip: 'Keluar',
            onPressed: () => ref.read(authControllerProvider.notifier).logout(),
            icon: const Icon(Icons.logout),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          Text(
            'Halo, ${user?.fullName ?? 'Pelanggan'}',
            style: Theme.of(context).textTheme.headlineSmall,
          ),
          const SizedBox(height: 6),
          const Text(
            'Pilih cabang untuk melihat menu yang tersedia.',
            style: TextStyle(color: AppColors.muted),
          ),
          const SizedBox(height: 24),
          const _CustomerAction(
            icon: Icons.storefront_outlined,
            title: 'Pilih cabang',
            description: 'Lihat menu dan ketersediaan di cabang terdekat.',
          ),
          const SizedBox(height: 12),
          const _CustomerAction(
            icon: Icons.receipt_long_outlined,
            title: 'Pesanan saya',
            description: 'Pantau status dan riwayat pesanan.',
          ),
        ],
      ),
    );
  }
}

class _CustomerAction extends StatelessWidget {
  const _CustomerAction({
    required this.icon,
    required this.title,
    required this.description,
  });

  final IconData icon;
  final String title;
  final String description;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ListTile(
        contentPadding: const EdgeInsets.all(16),
        leading: CircleAvatar(
          backgroundColor: AppColors.brandSoft,
          foregroundColor: AppColors.brand,
          child: Icon(icon),
        ),
        title: Text(title, style: const TextStyle(fontWeight: FontWeight.w700)),
        subtitle: Padding(
          padding: const EdgeInsets.only(top: 4),
          child: Text(description),
        ),
        trailing: const Icon(Icons.chevron_right),
      ),
    );
  }
}

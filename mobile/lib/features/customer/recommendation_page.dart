import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/format.dart';
import '../../core/theme.dart';
import '../../models/menu_item.dart';
import 'customer_store.dart';

class RecommendationPage extends ConsumerWidget {
  const RecommendationPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final branch = ref.watch(customerBranchProvider);
    final cart = ref.watch(customerCartProvider);
    final controller = ref.read(customerCartProvider.notifier);

    return Scaffold(
      appBar: AppBar(
        leading: IconButton(
          tooltip: 'Kembali',
          onPressed: () =>
              context.canPop() ? context.pop() : context.go('/pelanggan'),
          icon: const Icon(Icons.arrow_back),
        ),
        title: const Text('Rekomendasi Menu'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              gradient: const LinearGradient(
                colors: [AppColors.brandSoft, Color(0xFFFFF7ED)],
              ),
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: AppColors.border),
            ),
            child: const Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Icon(Icons.auto_awesome, color: AppColors.brand, size: 20),
                    SizedBox(width: 8),
                    Text(
                      'Pilihan untukmu',
                      style: TextStyle(fontWeight: FontWeight.w800),
                    ),
                  ],
                ),
                SizedBox(height: 6),
                Text(
                  'Layar ini menjadi slot rekomendasi menu. Nantinya isinya '
                  'dipersonalisasi oleh mesin rekomendasi (DSS).',
                  style: TextStyle(fontSize: 12, color: AppColors.ink2),
                ),
              ],
            ),
          ),
          const SizedBox(height: 16),
          const Text(
            'Menu populer',
            style: TextStyle(fontWeight: FontWeight.w800, fontSize: 14),
          ),
          const SizedBox(height: 8),
          for (final item in demoMenu.take(3)) ...[
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: AppColors.surface,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: AppColors.border),
              ),
              child: Row(
                children: [
                  Container(
                    width: 40,
                    height: 40,
                    decoration: BoxDecoration(
                      color: AppColors.brandSoft,
                      borderRadius: BorderRadius.circular(10),
                    ),
                    child: const Icon(
                      Icons.restaurant_outlined,
                      color: AppColors.brand,
                      size: 20,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          item.name,
                          style: const TextStyle(fontWeight: FontWeight.w700),
                        ),
                        Text(
                          formatRupiah(item.price),
                          style: const TextStyle(
                            fontSize: 12,
                            color: AppColors.brand,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                      ],
                    ),
                  ),
                  IconButton(
                    tooltip: 'Tambah ke keranjang',
                    onPressed: isMenuAvailableAt(item, branch)
                        ? () {
                            controller.add(item);
                            ScaffoldMessenger.of(context).showSnackBar(
                              SnackBar(
                                content: Text('${item.name} ditambahkan.'),
                              ),
                            );
                          }
                        : null,
                    icon: const Icon(Icons.add_circle_outline),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 8),
          ],
          const SizedBox(height: 8),
          Text(
            branch == null
                ? 'Pilih cabang dulu agar ketersediaan menu akurat.'
                : 'Ketersediaan mengikuti ${branch.name}.',
            style: const TextStyle(fontSize: 11, color: AppColors.muted),
          ),
          const SizedBox(height: 16),
          FilledButton(
            onPressed: () {
              if (cart.isEmpty) {
                context.go('/pelanggan');
              } else {
                context.push('/pelanggan/keranjang');
              }
            },
            child: Text(cart.isEmpty ? 'Kembali ke menu' : 'Lihat keranjang'),
          ),
        ],
      ),
    );
  }
}

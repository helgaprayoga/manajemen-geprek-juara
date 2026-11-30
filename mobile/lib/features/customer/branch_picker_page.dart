import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme.dart';
import '../../data/auth_repository.dart';
import '../../models/branch.dart';
import 'customer_store.dart';

class BranchPickerPage extends ConsumerWidget {
  const BranchPickerPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final selected = ref.watch(customerBranchProvider);
    final branches = ref.watch(authRepositoryProvider).publicBranches();

    return Scaffold(
      appBar: AppBar(
        leading: IconButton(
          tooltip: 'Kembali',
          onPressed: () =>
              context.canPop() ? context.pop() : context.go('/pelanggan'),
          icon: const Icon(Icons.arrow_back),
        ),
        title: const Text('Pilih cabang'),
      ),
      body: FutureBuilder<List<Branch>>(
        future: branches,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Text(
                  'Gagal memuat cabang. Periksa koneksi lalu coba lagi.',
                  textAlign: TextAlign.center,
                  style: TextStyle(color: AppColors.muted),
                ),
              ),
            );
          }
          final items = (snapshot.data ?? const <Branch>[])
              .where((branch) => branch.isActive)
              .toList(growable: false);
          if (items.isEmpty) {
            return const Center(
              child: Text(
                'Belum ada cabang aktif.',
                style: TextStyle(color: AppColors.muted),
              ),
            );
          }

          return ListView.separated(
            padding: const EdgeInsets.all(16),
            itemCount: items.length,
            separatorBuilder: (_, _) => const SizedBox(height: 10),
            itemBuilder: (context, index) {
              final branch = items[index];
              final active = branch.id == selected?.id;
              return InkWell(
                borderRadius: BorderRadius.circular(14),
                onTap: () {
                  ref.read(customerBranchProvider.notifier).select(branch);
                  if (context.canPop()) {
                    context.pop();
                  } else {
                    context.go('/pelanggan');
                  }
                },
                child: Container(
                  padding: const EdgeInsets.all(16),
                  decoration: BoxDecoration(
                    color: active ? AppColors.brandSoft : AppColors.surface,
                    borderRadius: BorderRadius.circular(14),
                    border: Border.all(
                      color: active ? AppColors.brand : AppColors.border,
                    ),
                  ),
                  child: Row(
                    children: [
                      CircleAvatar(
                        backgroundColor: active
                            ? AppColors.brand
                            : AppColors.surface2,
                        foregroundColor: active
                            ? Colors.white
                            : AppColors.brand,
                        child: const Icon(Icons.storefront_outlined),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              branch.name,
                              style: const TextStyle(
                                fontWeight: FontWeight.w700,
                              ),
                            ),
                            const SizedBox(height: 2),
                            Text(
                              'Kode ${branch.code}',
                              style: const TextStyle(
                                fontSize: 11,
                                color: AppColors.muted,
                              ),
                            ),
                          ],
                        ),
                      ),
                      if (active)
                        const Icon(Icons.check_circle, color: AppColors.brand),
                    ],
                  ),
                ),
              );
            },
          );
        },
      ),
    );
  }
}

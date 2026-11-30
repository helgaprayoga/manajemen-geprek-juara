import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/format.dart';
import '../../core/theme.dart';
import '../../data/auth_controller.dart';
import '../orders/order_store.dart';

class CustomerOrdersPage extends ConsumerStatefulWidget {
  const CustomerOrdersPage({super.key});

  @override
  ConsumerState<CustomerOrdersPage> createState() => _CustomerOrdersPageState();
}

class _CustomerOrdersPageState extends ConsumerState<CustomerOrdersPage> {
  Timer? _pollTimer;

  @override
  void initState() {
    super.initState();
    _pollTimer = Timer.periodic(const Duration(seconds: 10), (_) {
      ref.read(orderStoreProvider.notifier).sync();
    });
  }

  @override
  void dispose() {
    _pollTimer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final user = ref.watch(authControllerProvider).user;
    final store = ref.watch(orderStoreProvider);
    final orders = user == null
        ? const <SaleOrder>[]
        : store.ordersFor(user.email);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Pesanan Saya'),
        actions: [
          IconButton(
            tooltip: 'Muat ulang',
            onPressed: ref.read(orderStoreProvider.notifier).sync,
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: Column(
        children: [
          Container(
            width: double.infinity,
            color: AppColors.surface2,
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            child: Row(
              children: [
                const Icon(Icons.sync, size: 14, color: AppColors.muted),
                const SizedBox(width: 6),
                Expanded(
                  child: Text(
                    store.lastSyncedAt == null
                        ? 'Menunggu pembaruan status'
                        : 'Status diperbarui ${formatTime(store.lastSyncedAt!)} · otomatis tiap 10 detik',
                    style: const TextStyle(
                      fontSize: 11,
                      color: AppColors.muted,
                    ),
                  ),
                ),
              ],
            ),
          ),
          Expanded(
            child: orders.isEmpty
                ? Center(
                    child: Padding(
                      padding: const EdgeInsets.all(32),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const Icon(
                            Icons.receipt_long_outlined,
                            size: 44,
                            color: AppColors.muted,
                          ),
                          const SizedBox(height: 10),
                          const Text(
                            'Belum ada pesanan',
                            style: TextStyle(fontWeight: FontWeight.w800),
                          ),
                          const SizedBox(height: 4),
                          const Text(
                            'Pesanan yang kamu kirim akan muncul di sini.',
                            textAlign: TextAlign.center,
                            style: TextStyle(
                              fontSize: 12,
                              color: AppColors.muted,
                            ),
                          ),
                          const SizedBox(height: 16),
                          FilledButton(
                            onPressed: () => context.go('/pelanggan'),
                            child: const Text('Pesan sekarang'),
                          ),
                        ],
                      ),
                    ),
                  )
                : ListView.separated(
                    padding: const EdgeInsets.all(16),
                    itemCount: orders.length,
                    separatorBuilder: (_, _) => const SizedBox(height: 10),
                    itemBuilder: (context, index) =>
                        _CustomerOrderCard(order: orders[index]),
                  ),
          ),
        ],
      ),
    );
  }
}

class _CustomerOrderCard extends StatelessWidget {
  const _CustomerOrderCard({required this.order});

  final SaleOrder order;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: AppColors.surface,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: AppColors.border),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  order.code,
                  style: const TextStyle(fontWeight: FontWeight.w800),
                ),
              ),
              _StatusChip(status: order.status),
            ],
          ),
          const SizedBox(height: 2),
          Text(
            [
              formatDateTime(order.createdAt),
              order.orderType == OrderType.dineIn ? 'Dine in' : 'Take away',
              '${order.itemCount} item',
            ].join(' · '),
            style: const TextStyle(fontSize: 11, color: AppColors.muted),
          ),
          const Divider(height: 18),
          for (final line in order.lines)
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 2),
              child: Row(
                children: [
                  Text(
                    '${line.quantity}x',
                    style: const TextStyle(fontWeight: FontWeight.w700),
                  ),
                  const SizedBox(width: 8),
                  Expanded(child: Text(line.name)),
                  Text(formatRupiah(line.total)),
                ],
              ),
            ),
          const Divider(height: 18),
          Row(
            children: [
              const Text(
                'Total',
                style: TextStyle(fontWeight: FontWeight.w700),
              ),
              const Spacer(),
              Text(
                formatRupiah(order.total),
                style: const TextStyle(fontWeight: FontWeight.w800),
              ),
            ],
          ),
          if (order.cancelReason != null) ...[
            const SizedBox(height: 8),
            Text(
              'Alasan: ${order.cancelReason}',
              style: const TextStyle(fontSize: 11, color: AppColors.danger),
            ),
          ],
          const SizedBox(height: 8),
          Text(
            _statusHint(order.status),
            style: const TextStyle(fontSize: 11, color: AppColors.muted),
          ),
        ],
      ),
    );
  }

  String _statusHint(OrderStatus status) => switch (status) {
    OrderStatus.pending => 'Menunggu konfirmasi kasir.',
    OrderStatus.confirmed => 'Pesanan diterima dan sedang disiapkan.',
    OrderStatus.ready => 'Pesanan siap diambil.',
    OrderStatus.completed => 'Pesanan selesai. Terima kasih!',
    OrderStatus.cancelled => 'Pesanan dibatalkan oleh kasir.',
  };
}

class _StatusChip extends StatelessWidget {
  const _StatusChip({required this.status});

  final OrderStatus status;

  @override
  Widget build(BuildContext context) {
    final (background, foreground) = switch (status) {
      OrderStatus.pending => (AppColors.warningSoft, const Color(0xFF92400E)),
      OrderStatus.confirmed => (AppColors.brandSoft, AppColors.brand),
      OrderStatus.ready => (AppColors.successSoft, AppColors.success),
      OrderStatus.completed => (AppColors.surface2, AppColors.ink2),
      OrderStatus.cancelled => (AppColors.dangerSoft, AppColors.danger),
    };
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 4),
      decoration: BoxDecoration(
        color: background,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Text(
        status.label,
        style: TextStyle(
          fontSize: 10,
          fontWeight: FontWeight.w700,
          color: foreground,
        ),
      ),
    );
  }
}

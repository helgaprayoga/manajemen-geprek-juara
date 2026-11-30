import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/format.dart';
import '../../core/theme.dart';
import 'order_store.dart';

class OrdersPage extends ConsumerStatefulWidget {
  const OrdersPage({super.key});

  @override
  ConsumerState<OrdersPage> createState() => _OrdersPageState();
}

class _OrdersPageState extends ConsumerState<OrdersPage> {
  Timer? _pollTimer;

  @override
  void initState() {
    super.initState();
    _pollTimer = Timer.periodic(const Duration(seconds: 15), (_) {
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
    final state = ref.watch(orderStoreProvider);
    final controller = ref.read(orderStoreProvider.notifier);

    return DefaultTabController(
      length: 3,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Pesanan Masuk'),
          actions: [
            IconButton(
              tooltip: 'Simulasikan pesanan pelanggan',
              onPressed: controller.addIncomingCustomerOrder,
              icon: const Icon(Icons.add_alert_outlined),
            ),
            IconButton(
              tooltip: 'Sinkronkan sekarang',
              onPressed: controller.sync,
              icon: const Icon(Icons.refresh),
            ),
          ],
          bottom: const TabBar(
            tabs: [
              Tab(text: 'Menunggu'),
              Tab(text: 'Diproses'),
              Tab(text: 'Selesai'),
            ],
          ),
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
                      state.lastSyncedAt == null
                          ? 'Menunggu sinkronisasi pertama'
                          : 'Diperbarui ${formatTime(state.lastSyncedAt!)} · otomatis tiap 15 detik',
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
              child: TabBarView(
                children: [
                  _OrderList(
                    orders: state.pendingOrders,
                    emptyText: 'Tidak ada pesanan menunggu.',
                    builder: (order) => _OrderCard(
                      order: order,
                      actions: [
                        OutlinedButton(
                          onPressed: () =>
                              _rejectDialog(context, controller, order),
                          child: const Text('Tolak'),
                        ),
                        FilledButton(
                          onPressed: () => controller.confirm(order.id),
                          child: const Text('Konfirmasi'),
                        ),
                      ],
                    ),
                  ),
                  _OrderList(
                    orders: state.activeOrders,
                    emptyText: 'Tidak ada pesanan diproses.',
                    builder: (order) => _OrderCard(
                      order: order,
                      actions: [
                        FilledButton(
                          onPressed: () => controller.advance(order.id),
                          child: Text(
                            order.status == OrderStatus.confirmed
                                ? 'Tandai siap'
                                : 'Tandai selesai',
                          ),
                        ),
                      ],
                    ),
                  ),
                  _OrderList(
                    orders: state.finishedOrders,
                    emptyText: 'Belum ada pesanan selesai hari ini.',
                    builder: (order) => _OrderCard(order: order),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Future<void> _rejectDialog(
    BuildContext context,
    OrderStore controller,
    SaleOrder order,
  ) async {
    final reasonController = TextEditingController();
    final reason = await showDialog<String>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Tolak ${order.code}'),
        content: TextField(
          controller: reasonController,
          autofocus: true,
          maxLines: 3,
          decoration: const InputDecoration(
            labelText: 'Alasan penolakan',
            hintText: 'Contoh: menu habis',
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Batal'),
          ),
          FilledButton(
            onPressed: () {
              final value = reasonController.text.trim();
              if (value.isEmpty) return;
              Navigator.pop(context, value);
            },
            child: const Text('Tolak pesanan'),
          ),
        ],
      ),
    );
    reasonController.dispose();
    if (reason == null || reason.isEmpty) return;
    controller.reject(order.id, reason);
    if (!context.mounted) return;
    ScaffoldMessenger.of(
      context,
    ).showSnackBar(SnackBar(content: Text('${order.code} ditolak.')));
  }
}

class _OrderList extends StatelessWidget {
  const _OrderList({
    required this.orders,
    required this.emptyText,
    required this.builder,
  });

  final List<SaleOrder> orders;
  final String emptyText;
  final Widget Function(SaleOrder order) builder;

  @override
  Widget build(BuildContext context) {
    if (orders.isEmpty) {
      return Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.inbox_outlined, size: 40, color: AppColors.muted),
            const SizedBox(height: 8),
            Text(
              emptyText,
              style: const TextStyle(fontSize: 12, color: AppColors.muted),
            ),
          ],
        ),
      );
    }
    return ListView.separated(
      padding: const EdgeInsets.all(16),
      itemCount: orders.length,
      separatorBuilder: (_, _) => const SizedBox(height: 10),
      itemBuilder: (context, index) => builder(orders[index]),
    );
  }
}

class _OrderCard extends StatelessWidget {
  const _OrderCard({required this.order, this.actions = const []});

  final SaleOrder order;
  final List<Widget> actions;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: () => context.push('/pesanan/${order.id}'),
      borderRadius: BorderRadius.circular(14),
      child: Container(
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
                order.customerName ?? 'Kasir',
                order.channel == OrderChannel.customer
                    ? 'Pesanan pelanggan'
                    : 'Transaksi kasir',
                formatTime(order.createdAt),
                order.orderType == OrderType.dineIn ? 'Dine in' : 'Take away',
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
            if (actions.isNotEmpty) ...[
              const SizedBox(height: 12),
              Row(
                children: [
                  for (var index = 0; index < actions.length; index++) ...[
                    if (index > 0) const SizedBox(width: 8),
                    Expanded(child: actions[index]),
                  ],
                ],
              ),
            ],
          ],
        ),
      ),
    );
  }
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

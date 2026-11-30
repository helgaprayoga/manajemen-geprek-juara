import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/format.dart';
import '../../core/theme.dart';
import 'order_store.dart';

class TransactionsPage extends ConsumerWidget {
  const TransactionsPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(orderStoreProvider);
    final controller = ref.read(orderStoreProvider.notifier);
    final transactions = state.paidToday;

    return Scaffold(
      appBar: AppBar(title: const Text('Transaksi Hari Ini')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: AppColors.surface2,
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: AppColors.border),
            ),
            child: Row(
              children: [
                Expanded(
                  child: _Summary(
                    label: 'Transaksi',
                    value: '${transactions.length}',
                  ),
                ),
                Container(width: 1, height: 34, color: AppColors.border),
                Expanded(
                  child: _Summary(
                    label: 'Omzet',
                    value: formatRupiah(state.todayRevenue),
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 16),
          const Text(
            'Riwayat transaksi',
            style: TextStyle(fontWeight: FontWeight.w800, fontSize: 14),
          ),
          const SizedBox(height: 8),
          if (transactions.isEmpty)
            const Padding(
              padding: EdgeInsets.symmetric(vertical: 32),
              child: Center(
                child: Text(
                  'Belum ada transaksi hari ini.',
                  style: TextStyle(fontSize: 12, color: AppColors.muted),
                ),
              ),
            )
          else
            for (final order in transactions) ...[
              _TransactionCard(
                order: order,
                voidRequest: state.voidFor(order.id),
                onVoid: order.status == OrderStatus.cancelled
                    ? null
                    : () => _voidDialog(context, controller, order),
              ),
              const SizedBox(height: 10),
            ],
          const SizedBox(height: 8),
          if (state.voids.isNotEmpty) ...[
            const Text(
              'Pengajuan void / refund',
              style: TextStyle(fontWeight: FontWeight.w800, fontSize: 14),
            ),
            const SizedBox(height: 8),
            for (final request in state.voids)
              Container(
                margin: const EdgeInsets.only(bottom: 8),
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: AppColors.surface,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: AppColors.border),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            request.orderCode,
                            style: const TextStyle(fontWeight: FontWeight.w700),
                          ),
                        ),
                        Text(
                          request.status.label,
                          style: TextStyle(
                            fontSize: 10,
                            fontWeight: FontWeight.w700,
                            color: _voidColor(request.status),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 4),
                    Text(
                      request.reason,
                      style: const TextStyle(
                        fontSize: 11,
                        color: AppColors.muted,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      'Diajukan ${formatTime(request.createdAt)}',
                      style: const TextStyle(
                        fontSize: 10,
                        color: AppColors.muted,
                      ),
                    ),
                  ],
                ),
              ),
          ],
        ],
      ),
    );
  }

  Color _voidColor(VoidStatus status) => switch (status) {
    VoidStatus.pending => const Color(0xFF92400E),
    VoidStatus.approved => AppColors.success,
    VoidStatus.rejected => AppColors.danger,
  };

  Future<void> _voidDialog(
    BuildContext context,
    OrderStore controller,
    SaleOrder order,
  ) async {
    final reasonController = TextEditingController();
    final reason = await showDialog<String>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Ajukan void ${order.code}'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Nilai transaksi ${formatRupiah(order.total)}.',
              style: const TextStyle(fontSize: 12),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: reasonController,
              autofocus: true,
              maxLines: 3,
              decoration: const InputDecoration(
                labelText: 'Alasan void / refund',
              ),
            ),
          ],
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
            child: const Text('Kirim pengajuan'),
          ),
        ],
      ),
    );
    reasonController.dispose();
    if (reason == null || reason.isEmpty) return;
    controller.requestVoid(order.id, reason);
    if (!context.mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Pengajuan void dikirim ke Store Manager.')),
    );
  }
}

class _Summary extends StatelessWidget {
  const _Summary({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Text(
          label,
          style: const TextStyle(fontSize: 11, color: AppColors.muted),
        ),
        const SizedBox(height: 4),
        Text(
          value,
          style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
        ),
      ],
    );
  }
}

class _TransactionCard extends StatelessWidget {
  const _TransactionCard({
    required this.order,
    required this.voidRequest,
    required this.onVoid,
  });

  final SaleOrder order;
  final VoidRequest? voidRequest;
  final VoidCallback? onVoid;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: () => context.push('/transaksi/${order.id}'),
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
                Text(
                  formatRupiah(order.total),
                  style: const TextStyle(fontWeight: FontWeight.w800),
                ),
              ],
            ),
            const SizedBox(height: 2),
            Text(
              [
                formatTime(order.createdAt),
                order.paymentMethod == PaymentMethod.cash ? 'Tunai' : 'QRIS',
                order.orderType == OrderType.dineIn ? 'Dine in' : 'Take away',
                '${order.itemCount} item',
              ].join(' · '),
              style: const TextStyle(fontSize: 11, color: AppColors.muted),
            ),
            if (voidRequest != null) ...[
              const SizedBox(height: 6),
              Text(
                'Void: ${voidRequest!.status.label}',
                style: const TextStyle(
                  fontSize: 11,
                  fontWeight: FontWeight.w700,
                  color: AppColors.brand,
                ),
              ),
            ],
            if (onVoid != null) ...[
              const SizedBox(height: 6),
              Align(
                alignment: Alignment.centerRight,
                child: TextButton.icon(
                  onPressed:
                      order.status == OrderStatus.completed ||
                          order.status == OrderStatus.confirmed ||
                          order.status == OrderStatus.ready
                      ? onVoid
                      : null,
                  icon: const Icon(Icons.undo, size: 16),
                  label: const Text('Ajukan void'),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}

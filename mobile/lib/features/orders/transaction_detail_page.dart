import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/format.dart';
import '../../core/theme.dart';
import 'order_store.dart';

class TransactionDetailPage extends ConsumerWidget {
  const TransactionDetailPage({super.key, required this.orderId});

  final String orderId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(orderStoreProvider);
    SaleOrder? order;
    for (final candidate in state.orders) {
      if (candidate.id == orderId) order = candidate;
    }
    if (order == null) {
      return Scaffold(
        appBar: AppBar(title: const Text('Detail transaksi')),
        body: Center(child: Text('Transaksi tidak ditemukan.')),
      );
    }

    final request = state.voidFor(order.id);
    final canVoid = request == null && order.status != OrderStatus.cancelled;
    return Scaffold(
      appBar: AppBar(title: const Text('Detail transaksi')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text(order.code, style: Theme.of(context).textTheme.headlineSmall),
          const SizedBox(height: 4),
          Text(
            formatDateTime(order.createdAt),
            style: const TextStyle(color: AppColors.muted, fontSize: 12),
          ),
          const SizedBox(height: 16),
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: AppColors.surface2,
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: AppColors.border),
            ),
            child: Column(
              children: [
                for (final line in order.lines) _Line(line: line),
                const Divider(height: 24),
                Row(
                  children: [
                    const Text(
                      'Total',
                      style: TextStyle(fontWeight: FontWeight.w700),
                    ),
                    const Spacer(),
                    Text(
                      formatRupiah(order.total),
                      style: const TextStyle(
                        fontWeight: FontWeight.w800,
                        fontSize: 17,
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
          const SizedBox(height: 12),
          _Info(
            label: 'Metode pembayaran',
            value: order.paymentMethod == PaymentMethod.cash ? 'Tunai' : 'QRIS',
          ),
          _Info(
            label: 'Tipe pesanan',
            value: order.orderType == OrderType.dineIn
                ? 'Dine in'
                : 'Take away',
          ),
          _Info(label: 'Status', value: order.status.label),
          if (request != null) ...[
            const SizedBox(height: 14),
            Container(
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                color: AppColors.warningSoft,
                borderRadius: BorderRadius.circular(12),
              ),
              child: Row(
                children: [
                  const Icon(Icons.info_outline, color: Color(0xFF92400E)),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Text(
                      'Void / refund: ${request.status.label}\n${request.reason}',
                      style: const TextStyle(
                        fontSize: 12,
                        color: Color(0xFF92400E),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ],
          if (canVoid) ...[
            const SizedBox(height: 20),
            FilledButton.icon(
              onPressed: () => context.push('/transaksi/${order!.id}/void'),
              icon: const Icon(Icons.undo),
              label: const Text('Ajukan void / refund'),
            ),
          ],
        ],
      ),
    );
  }
}

class _Line extends StatelessWidget {
  const _Line({required this.line});
  final OrderLine line;
  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 5),
    child: Row(
      children: [
        Text(
          '${line.quantity}x',
          style: const TextStyle(fontWeight: FontWeight.w700),
        ),
        const SizedBox(width: 10),
        Expanded(child: Text(line.name)),
        Text(formatRupiah(line.total)),
      ],
    ),
  );
}

class _Info extends StatelessWidget {
  const _Info({required this.label, required this.value});
  final String label;
  final String value;
  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 5),
    child: Row(
      children: [
        Expanded(
          child: Text(
            label,
            style: const TextStyle(color: AppColors.muted, fontSize: 12),
          ),
        ),
        Text(
          value,
          style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w700),
        ),
      ],
    ),
  );
}

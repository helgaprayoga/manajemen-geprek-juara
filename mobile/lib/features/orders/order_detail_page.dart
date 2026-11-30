import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/format.dart';
import '../../core/theme.dart';
import 'order_store.dart';

class OrderDetailPage extends ConsumerWidget {
  const OrderDetailPage({super.key, required this.orderId});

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
        appBar: AppBar(title: const Text('Detail pesanan')),
        body: Center(child: Text('Pesanan tidak ditemukan.')),
      );
    }

    final voidRequest = state.voidFor(order.id);
    return Scaffold(
      appBar: AppBar(title: Text(order.code)),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          _Header(order: order),
          const SizedBox(height: 12),
          _Section(
            title: 'Item pesanan',
            child: Column(
              children: [
                for (final line in order.lines) ...[
                  Row(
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
                  if (line != order.lines.last) const Divider(height: 20),
                ],
                const Divider(height: 24),
                _ValueRow(
                  label: 'Total',
                  value: formatRupiah(order.total),
                  emphasized: true,
                ),
              ],
            ),
          ),
          const SizedBox(height: 12),
          _Section(
            title: 'Informasi pesanan',
            child: Column(
              children: [
                _ValueRow(
                  label: 'Dibuat',
                  value: formatDateTime(order.createdAt),
                ),
                _ValueRow(
                  label: 'Pelanggan',
                  value: order.customerName ?? 'Kasir',
                ),
                _ValueRow(
                  label: 'Tipe',
                  value: order.orderType == OrderType.dineIn
                      ? 'Dine in'
                      : 'Take away',
                ),
                _ValueRow(
                  label: 'Pembayaran',
                  value: order.paymentMethod == PaymentMethod.cash
                      ? 'Tunai'
                      : 'QRIS',
                ),
                if (order.cancelReason != null)
                  _ValueRow(
                    label: 'Alasan batal',
                    value: order.cancelReason!,
                    danger: true,
                  ),
              ],
            ),
          ),
          if (voidRequest != null) ...[
            const SizedBox(height: 12),
            _Section(
              title: 'Void / refund',
              child: _ValueRow(
                label: voidRequest.status.label,
                value: voidRequest.reason,
              ),
            ),
          ],
          if (order.channel == OrderChannel.cashier &&
              order.status != OrderStatus.cancelled) ...[
            const SizedBox(height: 16),
            OutlinedButton.icon(
              onPressed: () => context.push('/transaksi/${order!.id}'),
              icon: const Icon(Icons.receipt_long_outlined),
              label: const Text('Buka detail transaksi'),
            ),
          ],
        ],
      ),
    );
  }
}

class _Header extends StatelessWidget {
  const _Header({required this.order});

  final SaleOrder order;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(16),
    decoration: BoxDecoration(
      color: AppColors.brandSoft,
      borderRadius: BorderRadius.circular(16),
      border: Border.all(color: AppColors.brand.withValues(alpha: .15)),
    ),
    child: Row(
      children: [
        const Icon(
          Icons.receipt_long_outlined,
          color: AppColors.brand,
          size: 28,
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                order.code,
                style: const TextStyle(
                  fontWeight: FontWeight.w800,
                  fontSize: 18,
                ),
              ),
              const SizedBox(height: 3),
              Text(
                order.status.label,
                style: const TextStyle(
                  color: AppColors.brand,
                  fontSize: 12,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ],
          ),
        ),
      ],
    ),
  );
}

class _Section extends StatelessWidget {
  const _Section({required this.title, required this.child});

  final String title;
  final Widget child;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(14),
    decoration: BoxDecoration(
      color: AppColors.surface,
      borderRadius: BorderRadius.circular(14),
      border: Border.all(color: AppColors.border),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(title, style: const TextStyle(fontWeight: FontWeight.w800)),
        const SizedBox(height: 12),
        child,
      ],
    ),
  );
}

class _ValueRow extends StatelessWidget {
  const _ValueRow({
    required this.label,
    required this.value,
    this.emphasized = false,
    this.danger = false,
  });

  final String label;
  final String value;
  final bool emphasized;
  final bool danger;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 4),
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(
          child: Text(
            label,
            style: TextStyle(
              color: danger ? AppColors.danger : AppColors.muted,
              fontSize: 12,
            ),
          ),
        ),
        const SizedBox(width: 12),
        Flexible(
          child: Text(
            value,
            textAlign: TextAlign.right,
            style: TextStyle(
              fontWeight: emphasized ? FontWeight.w800 : FontWeight.w500,
              color: danger ? AppColors.danger : AppColors.ink,
              fontSize: emphasized ? 15 : 12,
            ),
          ),
        ),
      ],
    ),
  );
}

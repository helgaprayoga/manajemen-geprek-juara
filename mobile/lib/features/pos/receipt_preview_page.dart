import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/format.dart';
import '../../core/theme.dart';
import '../orders/order_store.dart';
import 'pos_controller.dart';

class ReceiptPreviewPage extends ConsumerWidget {
  const ReceiptPreviewPage({super.key, required this.order});

  final SaleOrder order;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return DefaultTabController(
      length: 2,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Pratinjau tiket & struk'),
          bottom: const TabBar(
            tabs: [
              Tab(text: 'Tiket dapur'),
              Tab(text: 'Struk pelanggan'),
            ],
          ),
        ),
        body: TabBarView(
          children: [
            _PreviewScroll(child: _KitchenTicket(order: order)),
            _PreviewScroll(child: _CustomerReceipt(order: order)),
          ],
        ),
        bottomNavigationBar: SafeArea(
          child: Padding(
            padding: const EdgeInsets.fromLTRB(20, 8, 20, 16),
            child: Row(
              children: [
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: () => _printFallback(context),
                    icon: const Icon(Icons.print_outlined),
                    label: const Text('Cetak'),
                    style: OutlinedButton.styleFrom(
                      minimumSize: const Size.fromHeight(48),
                    ),
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: FilledButton(
                    onPressed: () {
                      ref.read(posControllerProvider.notifier).clearCart();
                      Navigator.of(context).popUntil((route) => route.isFirst);
                    },
                    child: const Text('Transaksi baru'),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  void _printFallback(BuildContext context) {
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        content: Text(
          'Printer thermal belum terhubung. Pratinjau ditampilkan sebagai pengganti cetak.',
        ),
      ),
    );
  }
}

class _PreviewScroll extends StatelessWidget {
  const _PreviewScroll({required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(20),
      children: [
        Card(
          child: Padding(padding: const EdgeInsets.all(20), child: child),
        ),
        const SizedBox(height: 12),
        const Text(
          'Mode demo: bila printer ESC/POS tidak tersedia, gunakan pratinjau ini untuk menunjukkan tiket dapur dan struk.',
          style: TextStyle(fontSize: 11, color: AppColors.muted),
        ),
      ],
    );
  }
}

class _KitchenTicket extends StatelessWidget {
  const _KitchenTicket({required this.order});

  final SaleOrder order;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const Icon(
          Icons.soup_kitchen_outlined,
          size: 34,
          color: AppColors.brand,
        ),
        const SizedBox(height: 8),
        const Text(
          'TIKET DAPUR',
          textAlign: TextAlign.center,
          style: TextStyle(fontWeight: FontWeight.w800, letterSpacing: 1.4),
        ),
        const SizedBox(height: 4),
        Text(
          order.code,
          textAlign: TextAlign.center,
          style: const TextStyle(fontSize: 12, color: AppColors.muted),
        ),
        const Divider(height: 28),
        Text(
          order.orderType == OrderType.dineIn ? 'DINE IN' : 'TAKE AWAY',
          style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
        ),
        const SizedBox(height: 12),
        for (final line in order.lines)
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 4),
            child: Row(
              children: [
                Text(
                  '${line.quantity}x',
                  style: const TextStyle(fontWeight: FontWeight.w800),
                ),
                const SizedBox(width: 8),
                Expanded(child: Text(line.name)),
              ],
            ),
          ),
        const Divider(height: 28),
        Text(
          'Dicetak ${formatTime(order.createdAt)}',
          style: const TextStyle(fontSize: 11, color: AppColors.muted),
        ),
      ],
    );
  }
}

class _CustomerReceipt extends StatelessWidget {
  const _CustomerReceipt({required this.order});

  final SaleOrder order;

  String get _paymentLabel =>
      order.paymentMethod == PaymentMethod.cash ? 'Tunai' : 'QRIS';

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const Text(
          'GEPREK JUARA',
          textAlign: TextAlign.center,
          style: TextStyle(fontWeight: FontWeight.w800, letterSpacing: 1.2),
        ),
        const Text(
          'Cabang Kemang',
          textAlign: TextAlign.center,
          style: TextStyle(fontSize: 12, color: AppColors.muted),
        ),
        const Divider(height: 28),
        for (final line in order.lines)
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 4),
            child: Row(
              children: [
                Expanded(child: Text('${line.quantity}x ${line.name}')),
                Text(formatRupiah(line.total)),
              ],
            ),
          ),
        const Divider(height: 28),
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            const Text('Total', style: TextStyle(fontWeight: FontWeight.w700)),
            Text(
              formatRupiah(order.total),
              style: const TextStyle(fontWeight: FontWeight.w800),
            ),
          ],
        ),
        const SizedBox(height: 8),
        Text('Pembayaran: $_paymentLabel'),
        Text(
          'Tipe: ${order.orderType == OrderType.dineIn ? 'Dine in' : 'Take away'}',
        ),
        Text('Waktu: ${formatDateTime(order.createdAt)}'),
        const SizedBox(height: 12),
        Text(
          'ID: ${order.id}',
          style: const TextStyle(fontSize: 10, color: AppColors.muted),
        ),
      ],
    );
  }
}

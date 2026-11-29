import 'package:flutter/material.dart';

import '../../core/theme.dart';
import 'pos_controller.dart';
import 'pos_page.dart';

class ReceiptPreviewPage extends StatelessWidget {
  const ReceiptPreviewPage({super.key, required this.state});

  final PosState state;

  @override
  Widget build(BuildContext context) {
    final clientOrderId = 'GJ-${DateTime.now().millisecondsSinceEpoch}';
    return Scaffold(
      appBar: AppBar(title: const Text('Pratinjau tiket & struk')),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const Icon(
                    Icons.receipt_long_outlined,
                    size: 38,
                    color: AppColors.brand,
                  ),
                  const SizedBox(height: 8),
                  const Text(
                    'GEPREK JUARA',
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      fontWeight: FontWeight.w800,
                      letterSpacing: 1.2,
                    ),
                  ),
                  const Text(
                    'Cabang Kemang',
                    textAlign: TextAlign.center,
                    style: TextStyle(fontSize: 12, color: AppColors.muted),
                  ),
                  const Divider(height: 28),
                  for (final line in state.cart)
                    Padding(
                      padding: const EdgeInsets.symmetric(vertical: 4),
                      child: Row(
                        children: [
                          Expanded(
                            child: Text('${line.quantity}x ${line.item.name}'),
                          ),
                          Text(formatRupiah(line.total)),
                        ],
                      ),
                    ),
                  const Divider(height: 28),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      const Text(
                        'Total',
                        style: TextStyle(fontWeight: FontWeight.w700),
                      ),
                      Text(
                        formatRupiah(state.subtotal),
                        style: const TextStyle(fontWeight: FontWeight.w800),
                      ),
                    ],
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Pembayaran: ${state.paymentMethod == PaymentMethod.cash ? 'Tunai' : 'QRIS'}',
                  ),
                  Text(
                    'Tipe: ${state.orderType == OrderType.dineIn ? 'Dine in' : 'Take away'}',
                  ),
                  const SizedBox(height: 16),
                  Text(
                    'ID pesanan: $clientOrderId',
                    style: const TextStyle(
                      fontSize: 11,
                      color: AppColors.muted,
                    ),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 16),
          OutlinedButton.icon(
            onPressed: () {},
            icon: const Icon(Icons.print_outlined),
            label: const Text('Cetak tiket / struk'),
          ),
          const SizedBox(height: 8),
          FilledButton(
            onPressed: () =>
                Navigator.popUntil(context, (route) => route.isFirst),
            child: const Text('Transaksi baru'),
          ),
        ],
      ),
    );
  }
}

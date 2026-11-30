import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/format.dart';
import '../../core/theme.dart';
import 'order_store.dart';

class VoidRefundPage extends ConsumerStatefulWidget {
  const VoidRefundPage({super.key, required this.orderId});
  final String orderId;
  @override
  ConsumerState<VoidRefundPage> createState() => _VoidRefundPageState();
}

class _VoidRefundPageState extends ConsumerState<VoidRefundPage> {
  final _reasonController = TextEditingController();

  @override
  void dispose() {
    _reasonController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final state = ref.watch(orderStoreProvider);
    SaleOrder? order;
    for (final candidate in state.orders) {
      if (candidate.id == widget.orderId) order = candidate;
    }
    if (order == null) {
      return Scaffold(
        appBar: AppBar(title: const Text('Void / refund')),
        body: Center(child: Text('Transaksi tidak ditemukan.')),
      );
    }

    return Scaffold(
      appBar: AppBar(title: const Text('Ajukan void / refund')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text(
            'Pengajuan untuk ${order.code}',
            style: Theme.of(context).textTheme.titleLarge,
          ),
          const SizedBox(height: 6),
          Text(
            'Nilai transaksi ${formatRupiah(order.total)}. Pengajuan akan menunggu persetujuan Store Manager.',
            style: const TextStyle(color: AppColors.muted, fontSize: 12),
          ),
          const SizedBox(height: 20),
          TextField(
            controller: _reasonController,
            maxLines: 4,
            autofocus: true,
            decoration: const InputDecoration(
              labelText: 'Alasan void / refund',
              hintText: 'Contoh: pelanggan membatalkan pesanan',
            ),
          ),
          const SizedBox(height: 20),
          FilledButton(
            onPressed: _submit,
            child: const Text('Kirim pengajuan'),
          ),
        ],
      ),
    );
  }

  void _submit() {
    final reason = _reasonController.text.trim();
    if (reason.isEmpty) {
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(const SnackBar(content: Text('Alasan wajib diisi.')));
      return;
    }
    ref.read(orderStoreProvider.notifier).requestVoid(widget.orderId, reason);
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Pengajuan void dikirim ke Store Manager.')),
    );
    Navigator.of(context).pop();
  }
}

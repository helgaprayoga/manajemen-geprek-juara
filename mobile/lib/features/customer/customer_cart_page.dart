import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/format.dart';
import '../../core/theme.dart';
import '../../data/auth_controller.dart';
import '../orders/order_store.dart';
import 'customer_store.dart';

class CustomerCartPage extends ConsumerStatefulWidget {
  const CustomerCartPage({super.key});

  @override
  ConsumerState<CustomerCartPage> createState() => _CustomerCartPageState();
}

class _CustomerCartPageState extends ConsumerState<CustomerCartPage> {
  bool _submitting = false;

  Future<void> _submit() async {
    final user = ref.read(authControllerProvider).user;
    if (user == null) return;
    final cart = ref.read(customerCartProvider);
    if (cart.isEmpty) return;

    setState(() => _submitting = true);
    final order = ref.read(customerCartProvider.notifier).submit(user);
    if (!mounted) return;
    setState(() => _submitting = false);
    if (order == null) return;

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text('Pesanan ${order.code} terkirim ke kasir.')),
    );
    context.go('/pelanggan/pesanan');
  }

  @override
  Widget build(BuildContext context) {
    final cart = ref.watch(customerCartProvider);
    final branch = ref.watch(customerBranchProvider);
    final controller = ref.read(customerCartProvider.notifier);

    return Scaffold(
      appBar: AppBar(
        leading: IconButton(
          tooltip: 'Kembali',
          onPressed: () =>
              context.canPop() ? context.pop() : context.go('/pelanggan'),
          icon: const Icon(Icons.arrow_back),
        ),
        title: const Text('Keranjang'),
      ),
      body: cart.isEmpty
          ? Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(
                    Icons.shopping_bag_outlined,
                    size: 44,
                    color: AppColors.muted,
                  ),
                  const SizedBox(height: 10),
                  const Text(
                    'Keranjang masih kosong',
                    style: TextStyle(fontWeight: FontWeight.w700),
                  ),
                  const SizedBox(height: 4),
                  const Text(
                    'Tambahkan menu dari daftar untuk mulai memesan.',
                    style: TextStyle(fontSize: 12, color: AppColors.muted),
                  ),
                  const SizedBox(height: 16),
                  FilledButton(
                    onPressed: () => context.go('/pelanggan'),
                    child: const Text('Lihat menu'),
                  ),
                ],
              ),
            )
          : ListView(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
              children: [
                Row(
                  children: [
                    const Icon(
                      Icons.storefront_outlined,
                      size: 18,
                      color: AppColors.brand,
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        branch?.name ?? 'Cabang belum dipilih',
                        style: const TextStyle(fontWeight: FontWeight.w700),
                      ),
                    ),
                  ],
                ),
                const Divider(height: 24),
                for (final line in cart.lines) ...[
                  _CartLineTile(
                    name: line.item.name,
                    price: line.item.price,
                    quantity: line.quantity,
                    onIncrement: () => controller.increment(line.item.id),
                    onDecrement: () => controller.decrement(line.item.id),
                    onRemove: () => controller.removeLine(line.item.id),
                  ),
                  const Divider(height: 20),
                ],
                const SizedBox(height: 4),
                const Text(
                  'Tipe pesanan',
                  style: TextStyle(fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 8),
                SegmentedButton<OrderType>(
                  segments: const [
                    ButtonSegment(
                      value: OrderType.dineIn,
                      label: Text('Dine in'),
                      icon: Icon(Icons.table_restaurant_outlined),
                    ),
                    ButtonSegment(
                      value: OrderType.takeAway,
                      label: Text('Take away'),
                      icon: Icon(Icons.takeout_dining_outlined),
                    ),
                  ],
                  selected: {cart.orderType},
                  onSelectionChanged: (value) =>
                      controller.setOrderType(value.first),
                ),
                const SizedBox(height: 16),
                InkWell(
                  borderRadius: BorderRadius.circular(12),
                  onTap: () => context.push('/pelanggan/rekomendasi'),
                  child: Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: AppColors.brandSoft,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: const Row(
                      children: [
                        Icon(
                          Icons.auto_awesome_outlined,
                          color: AppColors.brand,
                          size: 20,
                        ),
                        SizedBox(width: 10),
                        Expanded(
                          child: Text(
                            'Butuh ide? Lihat rekomendasi menu.',
                            style: TextStyle(fontSize: 12),
                          ),
                        ),
                        Icon(
                          Icons.chevron_right,
                          color: AppColors.muted,
                          size: 18,
                        ),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 20),
                Container(
                  padding: const EdgeInsets.all(16),
                  decoration: BoxDecoration(
                    color: AppColors.surface2,
                    borderRadius: BorderRadius.circular(14),
                    border: Border.all(color: AppColors.border),
                  ),
                  child: Column(
                    children: [
                      _SummaryRow(
                        label: 'Jumlah item',
                        value: '${cart.totalItems}',
                      ),
                      const SizedBox(height: 6),
                      _SummaryRow(
                        label: 'Total',
                        value: formatRupiah(cart.subtotal),
                        emphasize: true,
                      ),
                      const SizedBox(height: 10),
                      const Row(
                        children: [
                          Icon(
                            Icons.info_outline,
                            size: 14,
                            color: AppColors.muted,
                          ),
                          SizedBox(width: 6),
                          Expanded(
                            child: Text(
                              'Pembayaran dilakukan di kasir saat pesanan dikonfirmasi.',
                              style: TextStyle(
                                fontSize: 11,
                                color: AppColors.muted,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 16),
                FilledButton.icon(
                  onPressed: _submitting ? null : _submit,
                  icon: _submitting
                      ? const SizedBox(
                          width: 16,
                          height: 16,
                          child: CircularProgressIndicator(
                            strokeWidth: 2,
                            color: Colors.white,
                          ),
                        )
                      : const Icon(Icons.send_outlined),
                  label: Text(_submitting ? 'Mengirim...' : 'Kirim pesanan'),
                ),
                const SizedBox(height: 8),
                TextButton(
                  onPressed: _submitting
                      ? null
                      : () {
                          controller.clear();
                          context.go('/pelanggan');
                        },
                  child: const Text('Kosongkan keranjang'),
                ),
              ],
            ),
    );
  }
}

class _CartLineTile extends StatelessWidget {
  const _CartLineTile({
    required this.name,
    required this.price,
    required this.quantity,
    required this.onIncrement,
    required this.onDecrement,
    required this.onRemove,
  });

  final String name;
  final int price;
  final int quantity;
  final VoidCallback onIncrement;
  final VoidCallback onDecrement;
  final VoidCallback onRemove;

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(name, style: const TextStyle(fontWeight: FontWeight.w700)),
              const SizedBox(height: 2),
              Text(
                formatRupiah(price),
                style: const TextStyle(fontSize: 12, color: AppColors.muted),
              ),
            ],
          ),
        ),
        IconButton(
          tooltip: 'Kurangi',
          onPressed: onDecrement,
          icon: const Icon(Icons.remove_circle_outline),
        ),
        Text('$quantity', style: const TextStyle(fontWeight: FontWeight.w800)),
        IconButton(
          tooltip: 'Tambah',
          onPressed: onIncrement,
          icon: const Icon(Icons.add_circle_outline),
        ),
        IconButton(
          tooltip: 'Hapus',
          onPressed: onRemove,
          icon: const Icon(Icons.close, size: 18),
        ),
      ],
    );
  }
}

class _SummaryRow extends StatelessWidget {
  const _SummaryRow({
    required this.label,
    required this.value,
    this.emphasize = false,
  });

  final String label;
  final String value;
  final bool emphasize;

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Expanded(
          child: Text(
            label,
            style: TextStyle(
              fontSize: emphasize ? 14 : 12,
              fontWeight: emphasize ? FontWeight.w700 : FontWeight.w500,
            ),
          ),
        ),
        Text(
          value,
          style: TextStyle(
            fontSize: emphasize ? 16 : 12,
            fontWeight: emphasize ? FontWeight.w800 : FontWeight.w600,
          ),
        ),
      ],
    );
  }
}

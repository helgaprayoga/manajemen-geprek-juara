import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/theme.dart';
import 'pos_controller.dart';
import 'receipt_preview_page.dart';

String formatRupiah(int value) {
  final digits = value.toString();
  final groups = <String>[];
  for (var end = digits.length; end > 0; end -= 3) {
    final start = (end - 3).clamp(0, end);
    groups.insert(0, digits.substring(start, end));
  }
  return 'Rp ${groups.join('.')}';
}

class PosPage extends ConsumerWidget {
  const PosPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(posControllerProvider);
    final controller = ref.read(posControllerProvider.notifier);
    final menu = controller.filteredMenu;
    const categories = ['Semua', 'Paket', 'Lauk', 'Minuman'];

    return Scaffold(
      appBar: AppBar(
        title: const Text('POS Kasir'),
        actions: [
          IconButton(
            tooltip: 'Kosongkan keranjang',
            onPressed: state.cart.isEmpty ? null : controller.clear,
            icon: const Icon(Icons.delete_sweep_outlined),
          ),
        ],
      ),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 10),
            child: TextField(
              onChanged: controller.setQuery,
              decoration: const InputDecoration(
                hintText: 'Cari menu...',
                prefixIcon: Icon(Icons.search),
              ),
            ),
          ),
          SizedBox(
            height: 42,
            child: ListView.separated(
              padding: const EdgeInsets.symmetric(horizontal: 16),
              scrollDirection: Axis.horizontal,
              itemCount: categories.length,
              separatorBuilder: (_, _) => const SizedBox(width: 8),
              itemBuilder: (context, index) {
                final category = categories[index];
                return ChoiceChip(
                  label: Text(category),
                  selected: state.category == category,
                  onSelected: (_) => controller.setCategory(category),
                );
              },
            ),
          ),
          const SizedBox(height: 8),
          Expanded(
            child: menu.isEmpty
                ? const Center(child: Text('Menu tidak ditemukan'))
                : GridView.builder(
                    padding: const EdgeInsets.fromLTRB(16, 8, 16, 120),
                    gridDelegate:
                        const SliverGridDelegateWithMaxCrossAxisExtent(
                          maxCrossAxisExtent: 240,
                          mainAxisExtent: 192,
                          crossAxisSpacing: 12,
                          mainAxisSpacing: 12,
                        ),
                    itemCount: menu.length,
                    itemBuilder: (context, index) => _MenuCard(
                      item: menu[index],
                      onAdd: () => controller.add(menu[index]),
                    ),
                  ),
          ),
        ],
      ),
      bottomSheet: state.cart.isEmpty
          ? null
          : SafeArea(
              child: Material(
                elevation: 10,
                color: AppColors.surface,
                child: InkWell(
                  onTap: () => _showCart(context, ref),
                  child: Padding(
                    padding: const EdgeInsets.fromLTRB(16, 12, 16, 14),
                    child: Row(
                      children: [
                        CircleAvatar(
                          backgroundColor: AppColors.brand,
                          foregroundColor: Colors.white,
                          child: Text('${state.totalItems}'),
                        ),
                        const SizedBox(width: 12),
                        const Expanded(
                          child: Text(
                            'Lihat keranjang',
                            style: TextStyle(fontWeight: FontWeight.w700),
                          ),
                        ),
                        Text(
                          formatRupiah(state.subtotal),
                          style: const TextStyle(fontWeight: FontWeight.w800),
                        ),
                        const SizedBox(width: 4),
                        const Icon(Icons.chevron_right),
                      ],
                    ),
                  ),
                ),
              ),
            ),
    );
  }

  Future<void> _showCart(BuildContext context, WidgetRef ref) async {
    await showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      showDragHandle: true,
      builder: (_) => _CartSheet(ref: ref),
    );
  }
}

class _MenuCard extends StatelessWidget {
  const _MenuCard({required this.item, required this.onAdd});

  final MenuItem item;
  final VoidCallback onAdd;

  @override
  Widget build(BuildContext context) {
    return Card(
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: item.available ? onAdd : null,
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: Container(
                  width: double.infinity,
                  decoration: BoxDecoration(
                    color: AppColors.brandSoft,
                    borderRadius: BorderRadius.circular(10),
                  ),
                  child: const Icon(
                    Icons.restaurant_outlined,
                    size: 34,
                    color: AppColors.brand,
                  ),
                ),
              ),
              const SizedBox(height: 10),
              Text(
                item.name,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
              const SizedBox(height: 3),
              Text(
                formatRupiah(item.price),
                style: const TextStyle(
                  color: AppColors.brand,
                  fontWeight: FontWeight.w700,
                ),
              ),
              const SizedBox(height: 6),
              Text(
                item.available ? 'Tersedia' : 'Habis',
                style: TextStyle(
                  fontSize: 11,
                  color: item.available ? AppColors.success : AppColors.danger,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _CartSheet extends ConsumerWidget {
  const _CartSheet({required this.ref});

  final WidgetRef ref;

  @override
  Widget build(BuildContext context, WidgetRef _) {
    final state = ref.watch(posControllerProvider);
    final controller = ref.read(posControllerProvider.notifier);
    final canPay =
        state.cart.isNotEmpty &&
        (state.paymentMethod == PaymentMethod.qris ||
            state.cashAmount >= state.subtotal);

    return SafeArea(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
        child: ListView(
          shrinkWrap: true,
          children: [
            Text(
              'Keranjang (${state.totalItems})',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 12),
            for (final line in state.cart)
              _CartLine(
                line: line,
                onChanged: (value) =>
                    controller.updateQuantity(line.item.id, value),
              ),
            const Divider(height: 24),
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
              selected: {state.orderType},
              onSelectionChanged: (value) =>
                  controller.setOrderType(value.first),
            ),
            const SizedBox(height: 16),
            const Text(
              'Pembayaran',
              style: TextStyle(fontWeight: FontWeight.w700),
            ),
            const SizedBox(height: 8),
            SegmentedButton<PaymentMethod>(
              segments: const [
                ButtonSegment(value: PaymentMethod.cash, label: Text('Tunai')),
                ButtonSegment(value: PaymentMethod.qris, label: Text('QRIS')),
              ],
              selected: {state.paymentMethod},
              onSelectionChanged: (value) =>
                  controller.setPaymentMethod(value.first),
            ),
            if (state.paymentMethod == PaymentMethod.cash) ...[
              const SizedBox(height: 12),
              TextField(
                keyboardType: TextInputType.number,
                onChanged: (value) =>
                    controller.setCashAmount(int.tryParse(value) ?? 0),
                decoration: InputDecoration(
                  labelText: 'Nominal tunai',
                  prefixText: 'Rp ',
                ),
              ),
              if (state.cashAmount >= state.subtotal)
                Padding(
                  padding: const EdgeInsets.only(top: 8),
                  child: Text(
                    'Kembalian ${formatRupiah(state.cashAmount - state.subtotal)}',
                    style: const TextStyle(
                      color: AppColors.success,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
            ],
            const SizedBox(height: 18),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                const Text(
                  'Total',
                  style: TextStyle(fontWeight: FontWeight.w700),
                ),
                Text(
                  formatRupiah(state.subtotal),
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 14),
            FilledButton.icon(
              onPressed: canPay
                  ? () {
                      Navigator.pop(context);
                      Navigator.push(
                        context,
                        MaterialPageRoute(
                          builder: (_) => ReceiptPreviewPage(state: state),
                        ),
                      );
                    }
                  : null,
              icon: const Icon(Icons.payments_outlined),
              label: const Text('Bayar dan lihat tiket'),
            ),
          ],
        ),
      ),
    );
  }
}

class _CartLine extends StatelessWidget {
  const _CartLine({required this.line, required this.onChanged});

  final CartLine line;
  final ValueChanged<int> onChanged;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(
        children: [
          Expanded(
            child: Text(
              line.item.name,
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
          ),
          IconButton(
            onPressed: () => onChanged(line.quantity - 1),
            icon: const Icon(Icons.remove_circle_outline),
            visualDensity: VisualDensity.compact,
          ),
          Text(
            '${line.quantity}',
            style: const TextStyle(fontWeight: FontWeight.w700),
          ),
          IconButton(
            onPressed: () => onChanged(line.quantity + 1),
            icon: const Icon(Icons.add_circle_outline),
            visualDensity: VisualDensity.compact,
          ),
          SizedBox(
            width: 78,
            child: Text(
              formatRupiah(line.total),
              textAlign: TextAlign.right,
              style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w700),
            ),
          ),
        ],
      ),
    );
  }
}

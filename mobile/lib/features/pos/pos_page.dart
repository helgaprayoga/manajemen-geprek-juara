import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../core/format.dart';
import '../../core/theme.dart';
import '../../data/auth_repository.dart';
import '../../models/branch.dart';
import 'pos_controller.dart';
import 'receipt_preview_page.dart';

final posBranchProvider = FutureProvider<Branch?>((ref) async {
  final branches = await ref.watch(authRepositoryProvider).branches();
  return branches.isEmpty ? null : branches.first;
});

class PosPage extends ConsumerWidget {
  const PosPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(posControllerProvider);
    final controller = ref.read(posControllerProvider.notifier);
    final menu = controller.filteredMenu;
    final branch = ref.watch(posBranchProvider);
    final categories = controller.categories;

    return Scaffold(
      appBar: AppBar(
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            const Text('POS Kasir'),
            Text(
              branch.when(
                data: (value) => value?.name ?? 'Cabang tidak tersedia',
                loading: () => 'Memuat cabang...',
                error: (_, _) => 'Gagal memuat cabang',
              ),
              style: const TextStyle(fontSize: 11, color: AppColors.muted),
            ),
          ],
        ),
        actions: [
          IconButton(
            tooltip: 'Kosongkan keranjang',
            onPressed: state.isEmpty ? null : controller.clearCart,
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
              textInputAction: TextInputAction.search,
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
                ? const _EmptyMenu()
                : GridView.builder(
                    padding: const EdgeInsets.fromLTRB(16, 8, 16, 130),
                    gridDelegate:
                        const SliverGridDelegateWithMaxCrossAxisExtent(
                          maxCrossAxisExtent: 260,
                          mainAxisExtent: 236,
                          crossAxisSpacing: 12,
                          mainAxisSpacing: 12,
                        ),
                    itemCount: menu.length,
                    itemBuilder: (context, index) {
                      final item = menu[index];
                      return _MenuCard(
                        item: item,
                        quantity: state.quantityOf(item.id),
                        onAdd: () => controller.add(item),
                        onIncrement: () => controller.increment(item.id),
                        onDecrement: () => controller.decrement(item.id),
                      );
                    },
                  ),
          ),
        ],
      ),
      bottomSheet: state.isEmpty
          ? null
          : SafeArea(
              child: Material(
                elevation: 10,
                color: AppColors.surface,
                child: InkWell(
                  onTap: () => showModalBottomSheet<void>(
                    context: context,
                    isScrollControlled: true,
                    showDragHandle: true,
                    builder: (_) => const CartSheet(),
                  ),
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
}

class _EmptyMenu extends StatelessWidget {
  const _EmptyMenu();

  @override
  Widget build(BuildContext context) {
    return const Center(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(Icons.search_off, size: 40, color: AppColors.muted),
          SizedBox(height: 8),
          Text(
            'Menu tidak ditemukan',
            style: TextStyle(fontWeight: FontWeight.w700, color: AppColors.ink),
          ),
          SizedBox(height: 4),
          Text(
            'Coba kata kunci atau kategori lain.',
            style: TextStyle(fontSize: 12, color: AppColors.muted),
          ),
        ],
      ),
    );
  }
}

class _MenuCard extends StatelessWidget {
  const _MenuCard({
    required this.item,
    required this.quantity,
    required this.onAdd,
    required this.onIncrement,
    required this.onDecrement,
  });

  final MenuItem item;
  final int quantity;
  final VoidCallback onAdd;
  final VoidCallback onIncrement;
  final VoidCallback onDecrement;

  @override
  Widget build(BuildContext context) {
    final selected = quantity > 0;
    return Card(
      clipBehavior: Clip.antiAlias,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(14),
        side: BorderSide(color: selected ? AppColors.brand : AppColors.border),
      ),
      child: InkWell(
        onTap: item.available ? onAdd : null,
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: Stack(
                  clipBehavior: Clip.none,
                  children: [
                    Positioned.fill(
                      child: DecoratedBox(
                        decoration: BoxDecoration(
                          color: AppColors.brandSoft,
                          borderRadius: BorderRadius.circular(10),
                        ),
                        child: const Center(
                          child: Icon(
                            Icons.restaurant_outlined,
                            size: 34,
                            color: AppColors.brand,
                          ),
                        ),
                      ),
                    ),
                    if (selected)
                      Positioned(
                        top: 6,
                        right: 6,
                        child: Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 8,
                            vertical: 3,
                          ),
                          decoration: BoxDecoration(
                            color: AppColors.brand,
                            borderRadius: BorderRadius.circular(999),
                          ),
                          child: Text(
                            '$quantity',
                            style: const TextStyle(
                              color: Colors.white,
                              fontSize: 11,
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                        ),
                      ),
                  ],
                ),
              ),
              const SizedBox(height: 10),
              Text(
                item.name,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
              const SizedBox(height: 2),
              Text(
                formatRupiah(item.price),
                style: const TextStyle(
                  color: AppColors.brand,
                  fontWeight: FontWeight.w700,
                  fontSize: 13,
                ),
              ),
              const SizedBox(height: 8),
              if (!item.available)
                const Text(
                  'Habis di cabang ini',
                  style: TextStyle(fontSize: 11, color: AppColors.danger),
                )
              else if (quantity == 0)
                SizedBox(
                  width: double.infinity,
                  child: OutlinedButton.icon(
                    onPressed: onAdd,
                    icon: const Icon(Icons.add, size: 16),
                    label: const Text('Tambah'),
                    style: OutlinedButton.styleFrom(
                      foregroundColor: AppColors.brand,
                      side: const BorderSide(color: AppColors.borderStrong),
                      minimumSize: const Size.fromHeight(34),
                      textStyle: GoogleFonts.manrope(
                        fontSize: 12,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ),
                )
              else
                _QuantityStepper(
                  quantity: quantity,
                  onIncrement: onIncrement,
                  onDecrement: onDecrement,
                ),
            ],
          ),
        ),
      ),
    );
  }
}

class _QuantityStepper extends StatelessWidget {
  const _QuantityStepper({
    required this.quantity,
    required this.onIncrement,
    required this.onDecrement,
  });

  final int quantity;
  final VoidCallback onIncrement;
  final VoidCallback onDecrement;

  @override
  Widget build(BuildContext context) {
    return Container(
      height: 34,
      decoration: BoxDecoration(
        color: AppColors.surface2,
        borderRadius: BorderRadius.circular(9),
        border: Border.all(color: AppColors.borderStrong),
      ),
      child: Row(
        children: [
          _StepperButton(
            tooltip: 'Kurangi',
            icon: Icons.remove,
            onPressed: onDecrement,
          ),
          Expanded(
            child: Text(
              '$quantity',
              textAlign: TextAlign.center,
              style: const TextStyle(fontWeight: FontWeight.w800),
            ),
          ),
          _StepperButton(
            tooltip: 'Tambah',
            icon: Icons.add,
            onPressed: onIncrement,
          ),
        ],
      ),
    );
  }
}

class _StepperButton extends StatelessWidget {
  const _StepperButton({
    required this.tooltip,
    required this.icon,
    required this.onPressed,
  });

  final String tooltip;
  final IconData icon;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) {
    return Tooltip(
      message: tooltip,
      child: InkWell(
        onTap: onPressed,
        borderRadius: BorderRadius.circular(9),
        child: SizedBox(
          width: 38,
          height: 34,
          child: Icon(icon, size: 16, color: AppColors.ink2),
        ),
      ),
    );
  }
}

class CartSheet extends ConsumerWidget {
  const CartSheet({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(posControllerProvider);
    final controller = ref.read(posControllerProvider.notifier);

    if (state.isEmpty) {
      return const SafeArea(
        child: Padding(
          padding: EdgeInsets.all(24),
          child: Text('Keranjang kosong.'),
        ),
      );
    }

    return SafeArea(
      child: Padding(
        padding: EdgeInsets.fromLTRB(
          20,
          0,
          20,
          20 + MediaQuery.viewInsetsOf(context).bottom,
        ),
        child: ListView(
          shrinkWrap: true,
          children: [
            Row(
              children: [
                Expanded(
                  child: Text(
                    'Keranjang (${state.totalItems})',
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                ),
                TextButton(
                  onPressed: controller.clearCart,
                  child: const Text('Kosongkan'),
                ),
              ],
            ),
            const SizedBox(height: 4),
            for (final line in state.cart)
              _CartLine(
                line: line,
                onIncrement: () => controller.increment(line.item.id),
                onDecrement: () => controller.decrement(line.item.id),
                onRemove: () => controller.removeLine(line.item.id),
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
              _CashField(
                key: ValueKey(state.subtotal),
                value: state.cashAmount,
                onChanged: controller.setCashAmount,
              ),
              if (state.cashAmount > 0 && state.cashAmount < state.subtotal)
                const Padding(
                  padding: EdgeInsets.only(top: 8),
                  child: Text(
                    'Nominal kurang dari total.',
                    style: TextStyle(fontSize: 12, color: AppColors.danger),
                  ),
                ),
              if (state.change > 0)
                Padding(
                  padding: const EdgeInsets.only(top: 8),
                  child: Text(
                    'Kembalian ${formatRupiah(state.change)}',
                    style: const TextStyle(
                      color: AppColors.success,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
            ],
            const SizedBox(height: 18),
            Container(
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                color: AppColors.surface2,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: AppColors.border),
              ),
              child: Row(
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
            ),
            const SizedBox(height: 14),
            FilledButton.icon(
              onPressed: state.canPay
                  ? () {
                      final order = controller.checkout();
                      if (order == null) return;
                      Navigator.pop(context);
                      Navigator.push(
                        context,
                        MaterialPageRoute(
                          builder: (_) => ReceiptPreviewPage(order: order),
                        ),
                      );
                    }
                  : null,
              icon: const Icon(Icons.payments_outlined),
              label: const Text('Bayar dan lihat tiket'),
            ),
            if (!state.canPay)
              const Padding(
                padding: EdgeInsets.only(top: 8),
                child: Text(
                  'Lengkapi nominal pembayaran untuk melanjutkan.',
                  textAlign: TextAlign.center,
                  style: TextStyle(fontSize: 11, color: AppColors.muted),
                ),
              ),
          ],
        ),
      ),
    );
  }
}

class _CashField extends StatefulWidget {
  const _CashField({super.key, required this.value, required this.onChanged});

  final int value;
  final ValueChanged<int> onChanged;

  @override
  State<_CashField> createState() => _CashFieldState();
}

class _CashFieldState extends State<_CashField> {
  late final TextEditingController _controller = TextEditingController(
    text: widget.value == 0 ? '' : widget.value.toString(),
  );

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return TextField(
      controller: _controller,
      keyboardType: TextInputType.number,
      onChanged: (value) => widget.onChanged(int.tryParse(value) ?? 0),
      decoration: const InputDecoration(
        labelText: 'Nominal tunai',
        prefixText: 'Rp ',
      ),
    );
  }
}

class _CartLine extends StatelessWidget {
  const _CartLine({
    required this.line,
    required this.onIncrement,
    required this.onDecrement,
    required this.onRemove,
  });

  final CartLine line;
  final VoidCallback onIncrement;
  final VoidCallback onDecrement;
  final VoidCallback onRemove;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  line.item.name,
                  style: const TextStyle(fontWeight: FontWeight.w600),
                ),
                Text(
                  formatRupiah(line.item.price),
                  style: const TextStyle(fontSize: 11, color: AppColors.muted),
                ),
              ],
            ),
          ),
          IconButton(
            tooltip: 'Kurangi',
            onPressed: onDecrement,
            icon: const Icon(Icons.remove_circle_outline),
            visualDensity: VisualDensity.compact,
          ),
          Text(
            '${line.quantity}',
            style: const TextStyle(fontWeight: FontWeight.w700),
          ),
          IconButton(
            tooltip: 'Tambah',
            onPressed: onIncrement,
            icon: const Icon(Icons.add_circle_outline),
            visualDensity: VisualDensity.compact,
          ),
          SizedBox(
            width: 88,
            child: Text(
              formatRupiah(line.total),
              textAlign: TextAlign.right,
              style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w700),
            ),
          ),
          IconButton(
            tooltip: 'Hapus item',
            onPressed: onRemove,
            icon: const Icon(Icons.close, size: 18),
            visualDensity: VisualDensity.compact,
          ),
        ],
      ),
    );
  }
}

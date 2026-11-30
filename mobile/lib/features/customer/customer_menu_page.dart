import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/format.dart';
import '../../core/theme.dart';
import '../../models/branch.dart';
import '../../models/menu_item.dart';
import 'customer_store.dart';

class CustomerMenuPage extends ConsumerStatefulWidget {
  const CustomerMenuPage({super.key});

  @override
  ConsumerState<CustomerMenuPage> createState() => _CustomerMenuPageState();
}

class _CustomerMenuPageState extends ConsumerState<CustomerMenuPage> {
  final _searchController = TextEditingController();
  String _query = '';
  String _category = 'Semua';

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final branch = ref.watch(customerBranchProvider);
    final cart = ref.watch(customerCartProvider);

    return Scaffold(
      appBar: AppBar(
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            const Text('Pesan makanan'),
            Text(
              branch?.name ?? 'Belum pilih cabang',
              style: const TextStyle(fontSize: 11, color: AppColors.muted),
            ),
          ],
        ),
        actions: [
          IconButton(
            tooltip: 'Pilih cabang',
            onPressed: () => context.push('/pelanggan/cabang'),
            icon: const Icon(Icons.storefront_outlined),
          ),
          IconButton(
            tooltip: 'Rekomendasi menu',
            onPressed: () => context.push('/pelanggan/rekomendasi'),
            icon: const Icon(Icons.auto_awesome_outlined),
          ),
        ],
      ),
      body: branch == null
          ? _NoBranch(onPick: () => context.push('/pelanggan/cabang'))
          : _buildMenu(branch, cart),
      bottomSheet: cart.isEmpty
          ? null
          : SafeArea(
              child: Material(
                elevation: 10,
                color: AppColors.surface,
                child: InkWell(
                  onTap: () => context.push('/pelanggan/keranjang'),
                  child: Padding(
                    padding: const EdgeInsets.fromLTRB(16, 12, 16, 14),
                    child: Row(
                      children: [
                        CircleAvatar(
                          backgroundColor: AppColors.brand,
                          foregroundColor: Colors.white,
                          child: Text('${cart.totalItems}'),
                        ),
                        const SizedBox(width: 12),
                        const Expanded(
                          child: Text(
                            'Lihat keranjang',
                            style: TextStyle(fontWeight: FontWeight.w700),
                          ),
                        ),
                        Text(
                          formatRupiah(cart.subtotal),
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

  Widget _buildMenu(Branch branch, CustomerCartState cart) {
    final controller = ref.read(customerCartProvider.notifier);
    final categories = <String>{
      'Semua',
      ...demoMenu.map((item) => item.category),
    };
    final query = _query.trim().toLowerCase();
    final menu = demoMenu
        .where((item) {
          final matchesCategory =
              _category == 'Semua' || item.category == _category;
          final matchesQuery =
              query.isEmpty ||
              item.name.toLowerCase().contains(query) ||
              item.description.toLowerCase().contains(query);
          return matchesCategory && matchesQuery;
        })
        .toList(growable: false);

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 12, 16, 8),
          child: TextField(
            controller: _searchController,
            textInputAction: TextInputAction.search,
            onChanged: (value) => setState(() => _query = value),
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
              final category = categories.elementAt(index);
              return ChoiceChip(
                label: Text(category),
                selected: _category == category,
                onSelected: (_) => setState(() => _category = category),
              );
            },
          ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 10, 16, 0),
          child: InkWell(
            borderRadius: BorderRadius.circular(14),
            onTap: () => context.push('/pelanggan/rekomendasi'),
            child: Container(
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                gradient: const LinearGradient(
                  colors: [AppColors.brandSoft, Color(0xFFFFF7ED)],
                ),
                borderRadius: BorderRadius.circular(14),
                border: Border.all(color: AppColors.border),
              ),
              child: Row(
                children: [
                  const CircleAvatar(
                    backgroundColor: AppColors.surface,
                    foregroundColor: AppColors.brand,
                    child: Icon(Icons.auto_awesome_outlined),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Rekomendasi untukmu',
                          style: TextStyle(fontWeight: FontWeight.w700),
                        ),
                        SizedBox(height: 2),
                        Text(
                          'Pilihan menu populer di ${branch.name}.',
                          style: TextStyle(
                            fontSize: 11,
                            color: AppColors.muted,
                          ),
                        ),
                      ],
                    ),
                  ),
                  const Icon(Icons.chevron_right, color: AppColors.muted),
                ],
              ),
            ),
          ),
        ),
        Expanded(
          child: menu.isEmpty
              ? const Center(
                  child: Text(
                    'Menu tidak ditemukan.',
                    style: TextStyle(color: AppColors.muted),
                  ),
                )
              : GridView.builder(
                  padding: const EdgeInsets.fromLTRB(16, 10, 16, 130),
                  gridDelegate: const SliverGridDelegateWithMaxCrossAxisExtent(
                    maxCrossAxisExtent: 260,
                    mainAxisExtent: 250,
                    crossAxisSpacing: 12,
                    mainAxisSpacing: 12,
                  ),
                  itemCount: menu.length,
                  itemBuilder: (context, index) {
                    final item = menu[index];
                    final available = isMenuAvailableAt(item, branch);
                    return _MenuCard(
                      item: item,
                      quantity: cart.quantityOf(item.id),
                      available: available,
                      onAdd: available ? () => controller.add(item) : null,
                      onIncrement: () => controller.increment(item.id),
                      onDecrement: () => controller.decrement(item.id),
                    );
                  },
                ),
        ),
      ],
    );
  }
}

class _NoBranch extends StatelessWidget {
  const _NoBranch({required this.onPick});

  final VoidCallback onPick;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(
              Icons.storefront_outlined,
              size: 48,
              color: AppColors.muted,
            ),
            const SizedBox(height: 12),
            const Text(
              'Pilih cabang dulu',
              style: TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
            ),
            const SizedBox(height: 6),
            const Text(
              'Menu dan ketersediaan mengikuti cabang yang kamu pilih.',
              textAlign: TextAlign.center,
              style: TextStyle(fontSize: 12, color: AppColors.muted),
            ),
            const SizedBox(height: 16),
            FilledButton.icon(
              onPressed: onPick,
              icon: const Icon(Icons.location_on_outlined),
              label: const Text('Pilih cabang'),
            ),
          ],
        ),
      ),
    );
  }
}

class _MenuCard extends StatelessWidget {
  const _MenuCard({
    required this.item,
    required this.quantity,
    required this.available,
    required this.onAdd,
    required this.onIncrement,
    required this.onDecrement,
  });

  final MenuItem item;
  final int quantity;
  final bool available;
  final VoidCallback? onAdd;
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
        onTap: onAdd,
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: Stack(
                  children: [
                    Positioned.fill(
                      child: DecoratedBox(
                        decoration: BoxDecoration(
                          color: available
                              ? AppColors.brandSoft
                              : AppColors.surface2,
                          borderRadius: BorderRadius.circular(10),
                        ),
                        child: Center(
                          child: Icon(
                            Icons.restaurant_outlined,
                            size: 34,
                            color: available
                                ? AppColors.brand
                                : AppColors.muted,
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
                    if (!available)
                      Positioned(
                        top: 6,
                        left: 6,
                        child: Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 8,
                            vertical: 3,
                          ),
                          decoration: BoxDecoration(
                            color: AppColors.surface,
                            borderRadius: BorderRadius.circular(999),
                          ),
                          child: const Text(
                            'Habis',
                            style: TextStyle(
                              fontSize: 10,
                              fontWeight: FontWeight.w700,
                              color: AppColors.danger,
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
              if (!available)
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
                      textStyle: const TextStyle(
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

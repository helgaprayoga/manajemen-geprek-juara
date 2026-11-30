import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/format.dart';
import '../../core/theme.dart';
import '../../models/menu_item.dart';
import 'customer_store.dart';

class _Package {
  const _Package({
    required this.name,
    required this.items,
    required this.reason,
  });

  final String name;
  final List<MenuItem> items;
  final String reason;

  int get total => items.fold(0, (sum, item) => sum + item.price);
}

class RecommendationPage extends ConsumerStatefulWidget {
  const RecommendationPage({super.key});

  @override
  ConsumerState<RecommendationPage> createState() => _RecommendationPageState();
}

class _RecommendationPageState extends ConsumerState<RecommendationPage> {
  final _budgetController = TextEditingController(text: '50000');
  int _people = 1;
  int _spicyTolerance = 3;
  String _category = 'Semua';
  String _priority = 'favorit';

  @override
  void dispose() {
    _budgetController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final branch = ref.watch(customerBranchProvider);
    final budget = int.tryParse(_budgetController.text.replaceAll('.', '')) ?? 0;
    final packages = _packages(branch, budget);

    return Scaffold(
      appBar: AppBar(
        leading: IconButton(
          tooltip: 'Kembali',
          onPressed: () =>
              context.canPop() ? context.pop() : context.go('/pelanggan'),
          icon: const Icon(Icons.arrow_back),
        ),
        title: const Text('Rekomendasi Menu'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: AppColors.brandSoft,
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: AppColors.border),
            ),
            child: const Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(Icons.auto_awesome, color: AppColors.brand, size: 20),
                SizedBox(width: 10),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text('Pilihan untukmu', style: TextStyle(fontWeight: FontWeight.w800)),
                      SizedBox(height: 5),
                      Text('DSS menyusun paket dari menu yang tersedia. Kamu tetap memilih sebelum masuk keranjang.', style: TextStyle(fontSize: 12, color: AppColors.ink2)),
                    ],
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 16),
          _buildInputs(),
          const SizedBox(height: 18),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text('Tiga paket rekomendasi', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 15)),
              Text(branch?.name ?? 'Pilih cabang', style: const TextStyle(fontSize: 11, color: AppColors.muted)),
            ],
          ),
          const SizedBox(height: 8),
          if (branch == null)
            _InfoCard(message: 'Pilih cabang dulu agar ketersediaan menu akurat.')
          else if (packages.isEmpty)
            _InfoCard(message: 'Belum ada paket yang sesuai. Coba naikkan anggaran atau longgarkan filter.')
          else
            for (final package in packages) ...[
              _PackageCard(package: package, budget: budget, people: _people, onSelect: () => _addPackage(package)),
              const SizedBox(height: 10),
            ],
        ],
      ),
    );
  }

  Widget _buildInputs() {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: AppColors.surface,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: AppColors.border),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text('Preferensi', style: TextStyle(fontWeight: FontWeight.w800)),
          const SizedBox(height: 10),
          TextField(
            controller: _budgetController,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Anggaran total', prefixText: 'Rp '),
            onChanged: (_) => setState(() {}),
          ),
          const SizedBox(height: 10),
          Row(
            children: [
              Expanded(child: DropdownButtonFormField<int>(initialValue: _people, decoration: const InputDecoration(labelText: 'Jumlah orang'), items: [1, 2, 3, 4, 5].map((value) => DropdownMenuItem(value: value, child: Text('$value orang'))).toList(), onChanged: (value) => setState(() => _people = value ?? 1))),
              const SizedBox(width: 10),
              Expanded(child: DropdownButtonFormField<String>(initialValue: _category, decoration: const InputDecoration(labelText: 'Kategori'), items: ['Semua', 'Paket', 'Lauk', 'Minuman'].map((value) => DropdownMenuItem(value: value, child: Text(value))).toList(), onChanged: (value) => setState(() => _category = value ?? 'Semua'))),
            ],
          ),
          const SizedBox(height: 10),
          DropdownButtonFormField<String>(initialValue: _priority, decoration: const InputDecoration(labelText: 'Prioritas'), items: const [DropdownMenuItem(value: 'hemat', child: Text('Hemat')), DropdownMenuItem(value: 'porsi', child: Text('Porsi lengkap')), DropdownMenuItem(value: 'favorit', child: Text('Menu favorit'))], onChanged: (value) => setState(() => _priority = value ?? 'favorit')),
          const SizedBox(height: 8),
          Row(
            children: [
              const Text('Toleransi pedas', style: TextStyle(fontSize: 12, color: AppColors.ink2)),
              Expanded(child: Slider(value: _spicyTolerance.toDouble(), min: 0, max: 5, divisions: 5, label: '$_spicyTolerance/5', onChanged: (value) => setState(() => _spicyTolerance = value.round()))),
              Text('$_spicyTolerance/5', style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w700)),
            ],
          ),
        ],
      ),
    );
  }

  List<_Package> _packages(dynamic branch, int budget) {
    if (branch == null) return const [];
    final available = demoMenu.where((item) {
      return isMenuAvailableAt(item, branch) && (_category == 'Semua' || item.category == _category);
    }).toList();
    if (available.isEmpty) return const [];

    MenuItem? find(String id) {
      for (final item in available) {
        if (item.id == id) return item;
      }
      return null;
    }

    final original = find('ayam-geprek-original');
    final cheese = find('ayam-geprek-keju');
    final side = find('kulit-crispy');
    final drink = find('es-teh');
    final fallback = available.take(2).toList(growable: false);
    final candidates = <_Package>[
      _Package(name: 'Paket Hemat', items: [?original, ?drink], reason: 'Harga paling rendah dengan minuman; cocok untuk prioritas hemat.'),
      _Package(name: 'Paket Favorit', items: [?cheese, ?drink], reason: 'Menu favorit pelanggan dengan porsi praktis untuk 1 orang.'),
      _Package(name: 'Paket Lengkap', items: [?original, ?side, ?drink], reason: 'Kombinasi nasi, lauk tambahan, dan minuman untuk porsi lebih lengkap.'),
    ];
    final sorted = candidates.where((item) => item.items.isNotEmpty).toList();
    if (_priority == 'hemat') {
      sorted.sort((a, b) => a.total.compareTo(b.total));
    } else if (_priority == 'porsi') {
      sorted.sort((a, b) => b.items.length.compareTo(a.items.length));
    }
    final matching = sorted.where((item) => item.total * _people <= budget).toList();
    if (matching.isNotEmpty) return matching.take(3).toList();
    if (fallback.isEmpty) return const [];
    return [_Package(name: 'Opsi terdekat', items: fallback, reason: 'Belum masuk anggaran. Naikkan anggaran agar paket utama tersedia.')];
  }

  void _addPackage(_Package package) {
    final controller = ref.read(customerCartProvider.notifier);
    for (final item in package.items) {
      for (var index = 0; index < _people; index++) {
        controller.add(item);
      }
    }
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('${package.name} ditambahkan ke keranjang.')));
    context.push('/pelanggan/keranjang');
  }
}

class _PackageCard extends StatelessWidget {
  const _PackageCard({required this.package, required this.budget, required this.people, required this.onSelect});

  final _Package package;
  final int budget;
  final int people;
  final VoidCallback onSelect;

  @override
  Widget build(BuildContext context) {
    final packageTotal = package.total * people;
    final remaining = budget - packageTotal;
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(color: AppColors.surface, borderRadius: BorderRadius.circular(14), border: Border.all(color: AppColors.border)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [Container(width: 40, height: 40, decoration: BoxDecoration(color: AppColors.brandSoft, borderRadius: BorderRadius.circular(10)), child: const Icon(Icons.restaurant_menu_outlined, color: AppColors.brand, size: 20)), const SizedBox(width: 12), Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(package.name, style: const TextStyle(fontWeight: FontWeight.w800)), Text(formatRupiah(packageTotal), style: const TextStyle(fontSize: 12, color: AppColors.brand, fontWeight: FontWeight.w700))])), Text(remaining >= 0 ? 'Sisa ${formatRupiah(remaining)}' : 'Di atas budget', style: TextStyle(fontSize: 11, color: remaining >= 0 ? AppColors.success : AppColors.danger, fontWeight: FontWeight.w700))]),
        const SizedBox(height: 10),
        Wrap(spacing: 6, runSpacing: 6, children: [for (final item in package.items) Chip(label: Text(item.name, style: const TextStyle(fontSize: 11)), visualDensity: VisualDensity.compact)]),
        const SizedBox(height: 8),
        Text(package.reason, style: const TextStyle(fontSize: 12, color: AppColors.muted, height: 1.4)),
        const SizedBox(height: 10),
        SizedBox(width: double.infinity, child: FilledButton.icon(onPressed: onSelect, icon: const Icon(Icons.shopping_bag_outlined, size: 18), label: const Text('Pesan paket ini'))),
      ]),
    );
  }
}

class _InfoCard extends StatelessWidget {
  const _InfoCard({required this.message});

  final String message;

  @override
  Widget build(BuildContext context) {
    return Container(padding: const EdgeInsets.all(16), decoration: BoxDecoration(color: AppColors.surface2, borderRadius: BorderRadius.circular(14), border: Border.all(color: AppColors.border)), child: Row(children: [const Icon(Icons.info_outline, color: AppColors.muted), const SizedBox(width: 10), Expanded(child: Text(message, style: const TextStyle(fontSize: 12, color: AppColors.ink2)))]));
  }
}

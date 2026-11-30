import 'branch.dart';

class MenuItem {
  const MenuItem({
    required this.id,
    required this.name,
    required this.category,
    required this.price,
    required this.description,
    this.available = true,
  });

  final String id;
  final String name;
  final String category;
  final int price;
  final String description;
  final bool available;
}

class CartLine {
  const CartLine({required this.item, required this.quantity});

  final MenuItem item;
  final int quantity;

  int get total => item.price * quantity;

  CartLine copyWith({int? quantity}) =>
      CartLine(item: item, quantity: quantity ?? this.quantity);
}

const demoMenu = [
  MenuItem(
    id: 'ayam-geprek-original',
    name: 'Ayam Geprek Original',
    category: 'Paket',
    price: 18000,
    description: 'Ayam crispy, sambal, dan nasi hangat',
  ),
  MenuItem(
    id: 'ayam-geprek-keju',
    name: 'Ayam Geprek Keju',
    category: 'Paket',
    price: 23000,
    description: 'Ayam crispy, sambal, keju, dan nasi',
  ),
  MenuItem(
    id: 'kulit-crispy',
    name: 'Kulit Crispy',
    category: 'Lauk',
    price: 12000,
    description: 'Kulit ayam renyah dengan sambal pilihan',
  ),
  MenuItem(
    id: 'tahu-tempe',
    name: 'Tahu Tempe',
    category: 'Lauk',
    price: 8000,
    description: 'Tahu dan tempe goreng',
  ),
  MenuItem(
    id: 'es-teh',
    name: 'Es Teh Manis',
    category: 'Minuman',
    price: 5000,
    description: 'Teh manis dingin',
  ),
  MenuItem(
    id: 'air-mineral',
    name: 'Air Mineral',
    category: 'Minuman',
    price: 4000,
    description: 'Air mineral botol',
  ),
];

const _branchMenuExceptions = <String, Set<String>>{
  'TBT': {'ayam-geprek-keju'},
  'DGO': {'tahu-tempe', 'air-mineral'},
};

bool isMenuAvailableAt(MenuItem item, Branch? branch) {
  if (!item.available) return false;
  if (branch == null) return true;
  final exceptions = _branchMenuExceptions[branch.code];
  return exceptions == null || !exceptions.contains(item.id);
}

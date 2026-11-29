import 'package:flutter_riverpod/flutter_riverpod.dart';

enum OrderType { dineIn, takeAway }

enum PaymentMethod { cash, qris }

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

class PosState {
  const PosState({
    this.query = '',
    this.category = 'Semua',
    this.orderType = OrderType.dineIn,
    this.paymentMethod = PaymentMethod.cash,
    this.cashAmount = 0,
    this.cart = const [],
  });

  final String query;
  final String category;
  final OrderType orderType;
  final PaymentMethod paymentMethod;
  final int cashAmount;
  final List<CartLine> cart;

  int get subtotal => cart.fold(0, (total, line) => total + line.total);
  int get totalItems => cart.fold(0, (total, line) => total + line.quantity);

  PosState copyWith({
    String? query,
    String? category,
    OrderType? orderType,
    PaymentMethod? paymentMethod,
    int? cashAmount,
    List<CartLine>? cart,
  }) => PosState(
    query: query ?? this.query,
    category: category ?? this.category,
    orderType: orderType ?? this.orderType,
    paymentMethod: paymentMethod ?? this.paymentMethod,
    cashAmount: cashAmount ?? this.cashAmount,
    cart: cart ?? this.cart,
  );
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

final posControllerProvider = NotifierProvider<PosController, PosState>(
  PosController.new,
);

class PosController extends Notifier<PosState> {
  @override
  PosState build() => const PosState();

  List<MenuItem> get filteredMenu {
    final query = state.query.trim().toLowerCase();
    return demoMenu
        .where((item) {
          final matchesCategory =
              state.category == 'Semua' || item.category == state.category;
          final matchesQuery =
              query.isEmpty || item.name.toLowerCase().contains(query);
          return matchesCategory && matchesQuery;
        })
        .toList(growable: false);
  }

  void setQuery(String value) => state = state.copyWith(query: value);

  void setCategory(String value) => state = state.copyWith(category: value);

  void setOrderType(OrderType value) =>
      state = state.copyWith(orderType: value);

  void setPaymentMethod(PaymentMethod value) => state = state.copyWith(
    paymentMethod: value,
    cashAmount: value == PaymentMethod.qris ? state.subtotal : state.cashAmount,
  );

  void setCashAmount(int value) => state = state.copyWith(cashAmount: value);

  void add(MenuItem item) {
    final index = state.cart.indexWhere((line) => line.item.id == item.id);
    if (index == -1) {
      state = state.copyWith(
        cart: [
          ...state.cart,
          CartLine(item: item, quantity: 1),
        ],
      );
      return;
    }
    updateQuantity(item.id, state.cart[index].quantity + 1);
  }

  void updateQuantity(String itemId, int quantity) {
    final next = state.cart
        .map(
          (line) =>
              line.item.id == itemId ? line.copyWith(quantity: quantity) : line,
        )
        .where((line) => line.quantity > 0)
        .toList(growable: false);
    state = state.copyWith(cart: next);
  }

  void clear() => state = state.copyWith(cart: const [], cashAmount: 0);
}

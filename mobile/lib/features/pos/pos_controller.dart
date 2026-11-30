import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../orders/order_store.dart';

export '../orders/order_store.dart' show OrderType, PaymentMethod;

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
  bool get isEmpty => cart.isEmpty;

  int get change => paymentMethod == PaymentMethod.qris || cashAmount < subtotal
      ? 0
      : cashAmount - subtotal;

  bool get canPay =>
      cart.isNotEmpty &&
      (paymentMethod == PaymentMethod.qris || cashAmount >= subtotal);

  int quantityOf(String itemId) {
    for (final line in cart) {
      if (line.item.id == itemId) return line.quantity;
    }
    return 0;
  }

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

  PosState cleared() =>
      PosState(query: query, category: category, orderType: orderType);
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

  List<String> get categories {
    final values = <String>{'Semua'};
    for (final item in demoMenu) {
      values.add(item.category);
    }
    return values.toList(growable: false);
  }

  List<MenuItem> get filteredMenu {
    final query = state.query.trim().toLowerCase();
    return demoMenu
        .where((item) {
          final matchesCategory =
              state.category == 'Semua' || item.category == state.category;
          final matchesQuery =
              query.isEmpty ||
              item.name.toLowerCase().contains(query) ||
              item.description.toLowerCase().contains(query);
          return matchesCategory && matchesQuery;
        })
        .toList(growable: false);
  }

  void setQuery(String value) => state = state.copyWith(query: value);

  void setCategory(String value) => state = state.copyWith(category: value);

  void setOrderType(OrderType value) =>
      state = state.copyWith(orderType: value);

  void setPaymentMethod(PaymentMethod value) {
    state = state.copyWith(
      paymentMethod: value,
      cashAmount: value == PaymentMethod.qris ? 0 : state.cashAmount,
    );
  }

  void setCashAmount(int value) => state = state.copyWith(cashAmount: value);

  void add(MenuItem item) {
    if (!item.available) return;
    updateQuantity(item.id, state.quantityOf(item.id) + 1);
  }

  void increment(String itemId) =>
      updateQuantity(itemId, state.quantityOf(itemId) + 1);

  void decrement(String itemId) =>
      updateQuantity(itemId, state.quantityOf(itemId) - 1);

  void updateQuantity(String itemId, int quantity) {
    final existing = state.cart.where((line) => line.item.id == itemId);
    if (existing.isEmpty) {
      final item = demoMenu.where((entry) => entry.id == itemId);
      if (item.isEmpty || quantity <= 0) return;
      state = state.copyWith(
        cart: [
          ...state.cart,
          CartLine(item: item.first, quantity: quantity),
        ],
      );
      return;
    }

    final next = state.cart
        .map(
          (line) =>
              line.item.id == itemId ? line.copyWith(quantity: quantity) : line,
        )
        .where((line) => line.quantity > 0)
        .toList(growable: false);
    state = state.copyWith(
      cart: next,
      cashAmount: next.isEmpty ? 0 : state.cashAmount,
    );
  }

  void removeLine(String itemId) => updateQuantity(itemId, 0);

  void clearCart() {
    state = state.copyWith(cart: const [], cashAmount: 0);
  }

  /// Membuat pesanan dari keranjang, lalu mengosongkan POS untuk transaksi
  /// berikutnya. Mengembalikan pesanan yang tersimpan agar struk dapat
  /// ditampilkan dari snapshot, bukan dari state keranjang yang sudah kosong.
  SaleOrder? checkout() {
    if (!state.canPay) return null;
    final order = ref
        .read(orderStoreProvider.notifier)
        .createCashierOrder(
          lines: [
            for (final line in state.cart)
              OrderLine(
                name: line.item.name,
                quantity: line.quantity,
                price: line.item.price,
              ),
          ],
          orderType: state.orderType,
          paymentMethod: state.paymentMethod,
        );
    state = state.cleared();
    return order;
  }
}

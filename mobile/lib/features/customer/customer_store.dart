import 'dart:math';

import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../models/auth_user.dart';
import '../../models/branch.dart';
import '../../models/menu_item.dart';
import '../orders/order_store.dart';

final customerBranchProvider = NotifierProvider<CustomerBranch, Branch?>(
  CustomerBranch.new,
);

class CustomerBranch extends Notifier<Branch?> {
  @override
  Branch? build() => null;

  void select(Branch? branch) {
    if (state?.id != branch?.id) {
      ref.read(customerCartProvider.notifier).clear();
    }
    state = branch;
  }
}

class CustomerCartState {
  const CustomerCartState({
    required this.clientOrderId,
    this.lines = const [],
    this.orderType = OrderType.dineIn,
  });

  final String clientOrderId;
  final List<CartLine> lines;
  final OrderType orderType;

  int get subtotal => lines.fold(0, (total, line) => total + line.total);
  int get totalItems => lines.fold(0, (total, line) => total + line.quantity);
  bool get isEmpty => lines.isEmpty;

  int quantityOf(String itemId) {
    for (final line in lines) {
      if (line.item.id == itemId) return line.quantity;
    }
    return 0;
  }

  CustomerCartState copyWith({
    String? clientOrderId,
    List<CartLine>? lines,
    OrderType? orderType,
  }) => CustomerCartState(
    clientOrderId: clientOrderId ?? this.clientOrderId,
    lines: lines ?? this.lines,
    orderType: orderType ?? this.orderType,
  );
}

final customerCartProvider =
    NotifierProvider<CustomerCartController, CustomerCartState>(
      CustomerCartController.new,
    );

class CustomerCartController extends Notifier<CustomerCartState> {
  @override
  CustomerCartState build() => CustomerCartState(clientOrderId: _newClientId());

  static String _newClientId() {
    final random = Random();
    return '${DateTime.now().microsecondsSinceEpoch}-'
        '${random.nextInt(1 << 32).toRadixString(16)}';
  }

  void setOrderType(OrderType value) =>
      state = state.copyWith(orderType: value);

  void add(MenuItem item) {
    final branch = ref.read(customerBranchProvider);
    if (!isMenuAvailableAt(item, branch)) return;
    updateQuantity(item.id, state.quantityOf(item.id) + 1);
  }

  void increment(String itemId) =>
      updateQuantity(itemId, state.quantityOf(itemId) + 1);

  void decrement(String itemId) =>
      updateQuantity(itemId, state.quantityOf(itemId) - 1);

  void updateQuantity(String itemId, int quantity) {
    final exists = state.lines.any((line) => line.item.id == itemId);
    if (!exists) {
      if (quantity <= 0) return;
      final match = demoMenu.where((item) => item.id == itemId);
      if (match.isEmpty) return;
      state = state.copyWith(
        lines: [
          ...state.lines,
          CartLine(item: match.first, quantity: quantity),
        ],
      );
      return;
    }

    final next = state.lines
        .map(
          (line) =>
              line.item.id == itemId ? line.copyWith(quantity: quantity) : line,
        )
        .where((line) => line.quantity > 0)
        .toList(growable: false);
    state = state.copyWith(lines: next);
  }

  void removeLine(String itemId) => updateQuantity(itemId, 0);

  void clear() {
    state = CustomerCartState(clientOrderId: _newClientId());
  }

  SaleOrder? submit(AuthUser user) {
    if (state.isEmpty) return null;
    final order = ref
        .read(orderStoreProvider.notifier)
        .createCustomerOrder(
          lines: [
            for (final line in state.lines)
              OrderLine(
                name: line.item.name,
                quantity: line.quantity,
                price: line.item.price,
              ),
          ],
          orderType: state.orderType,
          customerName: user.fullName,
          customerEmail: user.email,
          clientOrderId: state.clientOrderId,
        );
    clear();
    return order;
  }
}

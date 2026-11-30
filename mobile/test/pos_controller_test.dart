import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'package:geprekjuara_mobile/features/orders/order_store.dart';
import 'package:geprekjuara_mobile/features/pos/pos_controller.dart';

void main() {
  test('POS menghitung jumlah dan total keranjang', () {
    final container = ProviderContainer();
    addTearDown(container.dispose);
    final controller = container.read(posControllerProvider.notifier);

    controller.add(demoMenu.first);
    controller.add(demoMenu.first);
    controller.add(demoMenu[4]);

    final state = container.read(posControllerProvider);
    expect(state.totalItems, 3);
    expect(state.subtotal, 41000);
    expect(state.quantityOf(demoMenu.first.id), 2);
  });

  test('POS memfilter menu berdasarkan kategori dan pencarian', () {
    final container = ProviderContainer();
    addTearDown(container.dispose);
    final controller = container.read(posControllerProvider.notifier);

    controller.setCategory('Minuman');
    expect(
      controller.filteredMenu.every((item) => item.category == 'Minuman'),
      isTrue,
    );
    controller.setQuery('teh');
    expect(
      controller.filteredMenu.map((item) => item.name),
      contains('Es Teh Manis'),
    );
  });

  test('decrement menghapus baris saat jumlah mencapai nol', () {
    final container = ProviderContainer();
    addTearDown(container.dispose);
    final controller = container.read(posControllerProvider.notifier);

    controller.increment(demoMenu.first.id);
    controller.decrement(demoMenu.first.id);

    final state = container.read(posControllerProvider);
    expect(state.cart, isEmpty);
    expect(state.quantityOf(demoMenu.first.id), 0);
  });

  test('clearCart mengosongkan keranjang dan uang tunai', () {
    final container = ProviderContainer();
    addTearDown(container.dispose);
    final controller = container.read(posControllerProvider.notifier);

    controller.add(demoMenu.first);
    controller.setCashAmount(20000);
    controller.clearCart();

    final state = container.read(posControllerProvider);
    expect(state.cart, isEmpty);
    expect(state.cashAmount, 0);
    expect(state.totalItems, 0);
  });

  test('checkout menyimpan pesanan dan mengosongkan keranjang', () {
    final container = ProviderContainer();
    addTearDown(container.dispose);
    final controller = container.read(posControllerProvider.notifier);

    controller.add(demoMenu.first);
    controller.setCashAmount(20000);

    final order = controller.checkout();
    final posState = container.read(posControllerProvider);
    final store = container.read(orderStoreProvider);

    expect(order, isNotNull);
    expect(order!.total, 18000);
    expect(order.status, OrderStatus.confirmed);
    expect(posState.cart, isEmpty);
    expect(posState.cashAmount, 0);

    final saved = store.orders.firstWhere((entry) => entry.id == order.id);
    expect(saved.code, startsWith('KMG-'));
  });

  test('checkout ditolak bila uang tunai kurang dari total', () {
    final container = ProviderContainer();
    addTearDown(container.dispose);
    final controller = container.read(posControllerProvider.notifier);

    controller.add(demoMenu.first);
    controller.setCashAmount(10000);

    expect(controller.checkout(), isNull);
    expect(container.read(posControllerProvider).cart, isNotEmpty);
  });

  test('checkout QRIS tidak memerlukan uang tunai', () {
    final container = ProviderContainer();
    addTearDown(container.dispose);
    final controller = container.read(posControllerProvider.notifier);

    controller.add(demoMenu.first);
    controller.setPaymentMethod(PaymentMethod.qris);

    final order = controller.checkout();
    expect(order, isNotNull);
    expect(order!.paymentMethod, PaymentMethod.qris);
  });
}

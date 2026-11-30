import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'package:geprekjuara_mobile/features/customer/customer_store.dart';
import 'package:geprekjuara_mobile/features/orders/order_store.dart';
import 'package:geprekjuara_mobile/models/auth_user.dart';
import 'package:geprekjuara_mobile/models/branch.dart';
import 'package:geprekjuara_mobile/models/menu_item.dart';

void main() {
  late ProviderContainer container;

  setUp(() => container = ProviderContainer());
  tearDown(() => container.dispose());

  test('pelanggan dapat memilih cabang dan mengubah keranjang', () {
    final branch = const Branch(
      id: 2,
      code: 'TBT',
      name: 'Cabang Tebet',
      isActive: true,
    );
    final branchController = container.read(customerBranchProvider.notifier);
    final cartController = container.read(customerCartProvider.notifier);

    branchController.select(branch);
    cartController.add(demoMenu.first);
    cartController.increment(demoMenu.first.id);
    cartController.add(demoMenu[4]);

    final state = container.read(customerCartProvider);
    expect(container.read(customerBranchProvider), branch);
    expect(state.totalItems, 3);
    expect(state.subtotal, 41000);
    expect(state.quantityOf(demoMenu.first.id), 2);

    cartController.decrement(demoMenu.first.id);
    expect(
      container.read(customerCartProvider).quantityOf(demoMenu.first.id),
      1,
    );
  });

  test('submit mengirim pesanan pending dan mengosongkan keranjang', () {
    final controller = container.read(customerCartProvider.notifier);
    final user = const AuthUser(
      id: 20,
      email: 'customer-test@geprekjuara.test',
      fullName: 'Customer Test',
      roles: ['customer'],
      permissions: [],
      actorType: 'customer',
    );
    controller.add(demoMenu.first);

    final order = controller.submit(user);
    final state = container.read(customerCartProvider);

    expect(order, isNotNull);
    expect(order!.status, OrderStatus.pending);
    expect(order.channel, OrderChannel.customer);
    expect(order.customerEmail, user.email);
    expect(order.clientOrderId, isNotEmpty);
    expect(state.isEmpty, isTrue);
    expect(
      container.read(orderStoreProvider).ordersFor(user.email),
      contains(order),
    );
  });

  test('client order id mencegah pesanan pelanggan terduplikasi', () {
    final store = container.read(orderStoreProvider.notifier);
    const clientOrderId = 'client-order-test-1';
    const lines = [
      OrderLine(name: 'Ayam Geprek Original', quantity: 1, price: 18000),
    ];

    final first = store.createCustomerOrder(
      lines: lines,
      orderType: OrderType.takeAway,
      customerName: 'Customer Test',
      customerEmail: 'customer-test@geprekjuara.test',
      clientOrderId: clientOrderId,
    );
    final second = store.createCustomerOrder(
      lines: lines,
      orderType: OrderType.takeAway,
      customerName: 'Customer Test',
      customerEmail: 'customer-test@geprekjuara.test',
      clientOrderId: clientOrderId,
    );

    expect(second.id, first.id);
    expect(
      container
          .read(orderStoreProvider)
          .orders
          .where((order) => order.clientOrderId == clientOrderId),
      hasLength(1),
    );
  });

  test('pesanan pelanggan hanya menampilkan email pemiliknya', () {
    final store = container.read(orderStoreProvider.notifier);
    store.createCustomerOrder(
      lines: const [OrderLine(name: 'Es Teh Manis', quantity: 1, price: 5000)],
      orderType: OrderType.dineIn,
      customerName: 'Customer A',
      customerEmail: 'a@geprekjuara.test',
      clientOrderId: 'client-a',
    );
    store.createCustomerOrder(
      lines: const [OrderLine(name: 'Air Mineral', quantity: 1, price: 4000)],
      orderType: OrderType.dineIn,
      customerName: 'Customer B',
      customerEmail: 'b@geprekjuara.test',
      clientOrderId: 'client-b',
    );

    final orders = container
        .read(orderStoreProvider)
        .ordersFor('a@geprekjuara.test');
    expect(orders, hasLength(1));
    expect(orders.single.customerName, 'Customer A');
  });
}

import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'package:geprekjuara_mobile/features/orders/order_store.dart';

void main() {
  late ProviderContainer container;
  late OrderStore store;

  setUp(() {
    container = ProviderContainer();
    store = container.read(orderStoreProvider.notifier);
  });

  tearDown(() => container.dispose());

  OrderStoreState read() => container.read(orderStoreProvider);

  test('seed memuat pesanan masuk, aktif, dan selesai', () {
    final state = read();
    expect(state.pendingOrders, hasLength(2));
    expect(state.activeOrders, hasLength(1));
    expect(state.finishedOrders, hasLength(1));
  });

  test('konfirmasi memindahkan pesanan ke daftar aktif', () {
    final pending = read().pendingOrders.first;
    store.confirm(pending.id);

    final state = read();
    expect(state.pendingOrders.map((o) => o.id), isNot(contains(pending.id)));
    expect(state.activeOrders.map((o) => o.id), contains(pending.id));
  });

  test('advance berjalan confirmed -> ready -> completed', () {
    final order = read().activeOrders.first;
    expect(order.status, OrderStatus.confirmed);

    store.advance(order.id);
    expect(
      read().orders.firstWhere((o) => o.id == order.id).status,
      OrderStatus.ready,
    );

    store.advance(order.id);
    final completed = read().orders.firstWhere((o) => o.id == order.id);
    expect(completed.status, OrderStatus.completed);
    expect(read().activeOrders.map((o) => o.id), isNot(contains(order.id)));
  });

  test('reject membatalkan pesanan beserta alasannya', () {
    final pending = read().pendingOrders.first;
    store.reject(pending.id, 'Menu habis');

    final rejected = read().orders.firstWhere((o) => o.id == pending.id);
    expect(rejected.status, OrderStatus.cancelled);
    expect(rejected.cancelReason, 'Menu habis');
  });

  test('requestVoid hanya membuat satu pengajuan per pesanan', () {
    final order = read().pendingOrders.first;
    store.requestVoid(order.id, 'Salah input');
    store.requestVoid(order.id, 'Salah input lagi');

    final voids = read().voids.where((v) => v.orderId == order.id).toList();
    expect(voids, hasLength(1));
    expect(voids.first.status, VoidStatus.pending);
  });

  test('voidFor mengembalikan pengajuan sesuai pesanan', () {
    final order = read().pendingOrders.first;
    store.requestVoid(order.id, 'Salah input');

    expect(read().voidFor(order.id), isNotNull);
    expect(read().voidFor('tidak-ada'), isNull);
  });

  test('omzet hari ini tidak menghitung pesanan batal', () {
    final before = read().todayRevenue;
    final pending = read().pendingOrders.first;
    final amount = pending.total;

    store.reject(pending.id, 'Batal');

    expect(read().todayRevenue, before - amount);
  });

  test('sync memperbarui waktu sinkronisasi', () {
    final before = read().lastSyncedAt;
    store.sync();
    final after = read().lastSyncedAt;

    expect(after, isNotNull);
    if (before != null) {
      expect(after!.isBefore(before), isFalse);
    }
  });
}

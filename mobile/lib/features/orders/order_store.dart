import 'package:flutter_riverpod/flutter_riverpod.dart';

enum OrderType { dineIn, takeAway }

enum PaymentMethod { cash, qris }

enum OrderStatus { pending, confirmed, ready, completed, cancelled }

extension OrderStatusX on OrderStatus {
  String get label => switch (this) {
    OrderStatus.pending => 'Menunggu',
    OrderStatus.confirmed => 'Dikonfirmasi',
    OrderStatus.ready => 'Siap',
    OrderStatus.completed => 'Selesai',
    OrderStatus.cancelled => 'Dibatalkan',
  };
}

enum OrderChannel { cashier, customer }

class OrderLine {
  const OrderLine({
    required this.name,
    required this.quantity,
    required this.price,
  });

  final String name;
  final int quantity;
  final int price;

  int get total => price * quantity;
}

class SaleOrder {
  const SaleOrder({
    required this.id,
    required this.code,
    required this.lines,
    required this.orderType,
    required this.paymentMethod,
    required this.status,
    required this.channel,
    required this.createdAt,
    this.customerName,
    this.customerEmail,
    this.clientOrderId,
    this.cancelReason,
  });

  final String id;
  final String code;
  final List<OrderLine> lines;
  final OrderType orderType;
  final PaymentMethod paymentMethod;
  final OrderStatus status;
  final OrderChannel channel;
  final DateTime createdAt;
  final String? customerName;
  final String? customerEmail;
  final String? clientOrderId;
  final String? cancelReason;

  int get total => lines.fold(0, (sum, line) => sum + line.total);
  int get itemCount => lines.fold(0, (sum, line) => sum + line.quantity);
  bool get isActive =>
      status == OrderStatus.confirmed || status == OrderStatus.ready;

  SaleOrder copyWith({OrderStatus? status, String? cancelReason}) => SaleOrder(
    id: id,
    code: code,
    lines: lines,
    orderType: orderType,
    paymentMethod: paymentMethod,
    status: status ?? this.status,
    channel: channel,
    createdAt: createdAt,
    customerName: customerName,
    customerEmail: customerEmail,
    clientOrderId: clientOrderId,
    cancelReason: cancelReason ?? this.cancelReason,
  );
}

enum VoidStatus { pending, approved, rejected }

extension VoidStatusX on VoidStatus {
  String get label => switch (this) {
    VoidStatus.pending => 'Menunggu approval',
    VoidStatus.approved => 'Disetujui',
    VoidStatus.rejected => 'Ditolak',
  };
}

class VoidRequest {
  const VoidRequest({
    required this.id,
    required this.orderId,
    required this.orderCode,
    required this.reason,
    required this.status,
    required this.createdAt,
  });

  final String id;
  final String orderId;
  final String orderCode;
  final String reason;
  final VoidStatus status;
  final DateTime createdAt;
}

class OrderStoreState {
  const OrderStoreState({
    this.orders = const [],
    this.voids = const [],
    this.lastSyncedAt,
  });

  final List<SaleOrder> orders;
  final List<VoidRequest> voids;
  final DateTime? lastSyncedAt;

  List<SaleOrder> get pendingOrders =>
      orders.where((order) => order.status == OrderStatus.pending).toList();

  List<SaleOrder> get activeOrders =>
      orders.where((order) => order.isActive).toList();

  List<SaleOrder> get finishedOrders => orders
      .where(
        (order) =>
            order.status == OrderStatus.completed ||
            order.status == OrderStatus.cancelled,
      )
      .toList();

  List<SaleOrder> get paidToday => orders
      .where((order) => order.status != OrderStatus.cancelled)
      .toList(growable: false);

  List<SaleOrder> ordersFor(String email) {
    final normalized = email.toLowerCase().trim();
    return orders
        .where(
          (order) => order.customerEmail?.toLowerCase().trim() == normalized,
        )
        .toList(growable: false);
  }

  int get todayRevenue => paidToday.fold(0, (sum, order) => sum + order.total);

  VoidRequest? voidFor(String orderId) {
    for (final request in voids) {
      if (request.orderId == orderId) return request;
    }
    return null;
  }

  OrderStoreState copyWith({
    List<SaleOrder>? orders,
    List<VoidRequest>? voids,
    DateTime? lastSyncedAt,
  }) => OrderStoreState(
    orders: orders ?? this.orders,
    voids: voids ?? this.voids,
    lastSyncedAt: lastSyncedAt ?? this.lastSyncedAt,
  );
}

final orderStoreProvider = NotifierProvider<OrderStore, OrderStoreState>(
  OrderStore.new,
);

class OrderStore extends Notifier<OrderStoreState> {
  int _sequence = 0;
  int _customerSequence = 3;

  @override
  OrderStoreState build() {
    final now = DateTime.now();
    return OrderStoreState(
      lastSyncedAt: now,
      orders: [
        SaleOrder(
          id: 'seed-1',
          code: 'PES-0001',
          lines: const [
            OrderLine(name: 'Ayam Geprek Original', quantity: 1, price: 18000),
            OrderLine(name: 'Es Teh Manis', quantity: 1, price: 5000),
          ],
          orderType: OrderType.dineIn,
          paymentMethod: PaymentMethod.qris,
          status: OrderStatus.pending,
          channel: OrderChannel.customer,
          customerName: 'Rina',
          createdAt: now.subtract(const Duration(minutes: 12)),
        ),
        SaleOrder(
          id: 'seed-2',
          code: 'PES-0002',
          lines: const [
            OrderLine(name: 'Ayam Geprek Keju', quantity: 2, price: 23000),
          ],
          orderType: OrderType.takeAway,
          paymentMethod: PaymentMethod.cash,
          status: OrderStatus.pending,
          channel: OrderChannel.customer,
          customerName: 'Budi',
          createdAt: now.subtract(const Duration(minutes: 6)),
        ),
        SaleOrder(
          id: 'seed-3',
          code: 'PES-0003',
          lines: const [
            OrderLine(name: 'Kulit Crispy', quantity: 1, price: 12000),
          ],
          orderType: OrderType.dineIn,
          paymentMethod: PaymentMethod.cash,
          status: OrderStatus.confirmed,
          channel: OrderChannel.customer,
          customerName: 'Sari',
          createdAt: now.subtract(const Duration(minutes: 3)),
        ),
        SaleOrder(
          id: 'seed-4',
          code: 'KMG-0001',
          lines: const [
            OrderLine(name: 'Ayam Geprek Original', quantity: 2, price: 18000),
          ],
          orderType: OrderType.dineIn,
          paymentMethod: PaymentMethod.cash,
          status: OrderStatus.completed,
          channel: OrderChannel.cashier,
          createdAt: now.subtract(const Duration(hours: 1)),
        ),
      ],
      voids: [
        VoidRequest(
          id: 'void-seed',
          orderId: 'seed-4',
          orderCode: 'KMG-0001',
          reason: 'Pelanggan membatalkan pesanan sebelum disajikan.',
          status: VoidStatus.approved,
          createdAt: now.subtract(const Duration(minutes: 40)),
        ),
      ],
    );
  }

  String _nextCode() {
    _sequence += 1;
    return 'KMG-${(1000 + _sequence).toString()}';
  }

  String _nextCustomerCode() {
    _customerSequence += 1;
    return 'PES-${_customerSequence.toString().padLeft(4, '0')}';
  }

  SaleOrder createCustomerOrder({
    required List<OrderLine> lines,
    required OrderType orderType,
    required String customerName,
    required String customerEmail,
    required String clientOrderId,
  }) {
    for (final order in state.orders) {
      if (order.clientOrderId == clientOrderId) return order;
    }

    final order = SaleOrder(
      id: 'order-${DateTime.now().microsecondsSinceEpoch}',
      code: _nextCustomerCode(),
      lines: lines,
      orderType: orderType,
      paymentMethod: PaymentMethod.cash,
      status: OrderStatus.pending,
      channel: OrderChannel.customer,
      customerName: customerName,
      customerEmail: customerEmail,
      clientOrderId: clientOrderId,
      createdAt: DateTime.now(),
    );
    state = state.copyWith(orders: [order, ...state.orders]);
    return order;
  }

  SaleOrder createCashierOrder({
    required List<OrderLine> lines,
    required OrderType orderType,
    required PaymentMethod paymentMethod,
  }) {
    final order = SaleOrder(
      id: 'order-${DateTime.now().microsecondsSinceEpoch}',
      code: _nextCode(),
      lines: lines,
      orderType: orderType,
      paymentMethod: paymentMethod,
      status: OrderStatus.confirmed,
      channel: OrderChannel.cashier,
      createdAt: DateTime.now(),
    );
    state = state.copyWith(orders: [order, ...state.orders]);
    return order;
  }

  void confirm(String orderId) {
    _updateStatus(orderId, OrderStatus.confirmed);
  }

  void reject(String orderId, String reason) {
    state = state.copyWith(
      orders: [
        for (final order in state.orders)
          if (order.id == orderId)
            order.copyWith(status: OrderStatus.cancelled, cancelReason: reason)
          else
            order,
      ],
    );
  }

  void advance(String orderId) {
    for (final order in state.orders) {
      if (order.id != orderId) continue;
      final next = switch (order.status) {
        OrderStatus.confirmed => OrderStatus.ready,
        OrderStatus.ready => OrderStatus.completed,
        _ => null,
      };
      if (next != null) _updateStatus(orderId, next);
      return;
    }
  }

  void addIncomingCustomerOrder() {
    final now = DateTime.now();
    final order = SaleOrder(
      id: 'order-${now.microsecondsSinceEpoch}',
      code: _nextCustomerCode(),
      lines: const [
        OrderLine(name: 'Ayam Geprek Original', quantity: 1, price: 18000),
        OrderLine(name: 'Tahu Tempe', quantity: 1, price: 8000),
      ],
      orderType: OrderType.takeAway,
      paymentMethod: PaymentMethod.qris,
      status: OrderStatus.pending,
      channel: OrderChannel.customer,
      customerName: 'Pelanggan baru',
      createdAt: now,
    );
    state = state.copyWith(orders: [order, ...state.orders]);
  }

  void requestVoid(String orderId, String reason) {
    SaleOrder? target;
    for (final order in state.orders) {
      if (order.id == orderId) target = order;
    }
    if (target == null) return;
    if (state.voids.any((request) => request.orderId == orderId)) return;

    final request = VoidRequest(
      id: 'void-${DateTime.now().microsecondsSinceEpoch}',
      orderId: orderId,
      orderCode: target.code,
      reason: reason,
      status: VoidStatus.pending,
      createdAt: DateTime.now(),
    );
    state = state.copyWith(voids: [request, ...state.voids]);
  }

  void sync() {
    state = state.copyWith(lastSyncedAt: DateTime.now());
  }

  void _updateStatus(String orderId, OrderStatus status) {
    state = state.copyWith(
      orders: [
        for (final order in state.orders)
          if (order.id == orderId) order.copyWith(status: status) else order,
      ],
    );
  }
}

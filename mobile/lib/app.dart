import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import 'core/theme.dart';
import 'data/auth_controller.dart';
import 'features/auth/login_page.dart';
import 'features/auth/register_page.dart';
import 'features/customer/branch_picker_page.dart';
import 'features/customer/customer_cart_page.dart';
import 'features/customer/customer_menu_page.dart';
import 'features/customer/customer_orders_page.dart';
import 'features/customer/customer_profile_page.dart';
import 'features/customer/customer_shell.dart';
import 'features/customer/recommendation_page.dart';
import 'features/knowledge/knowledge_page.dart';
import 'features/notifications/notification_center_page.dart';
import 'features/orders/orders_page.dart';
import 'features/orders/order_detail_page.dart';
import 'features/orders/transaction_detail_page.dart';
import 'features/orders/transactions_page.dart';
import 'features/orders/void_refund_page.dart';
import 'features/placeholder/forbidden_page.dart';
import 'features/pos/pos_page.dart';
import 'features/profile/staff_profile_page.dart';
import 'features/shell/app_shell.dart';
import 'features/splash/splash_page.dart';
import 'features/workforce/workforce_page.dart';

class GeprekApp extends ConsumerStatefulWidget {
  const GeprekApp({super.key});

  @override
  ConsumerState<GeprekApp> createState() => _GeprekAppState();
}

class _GeprekAppState extends ConsumerState<GeprekApp> {
  late final GoRouter _router;

  @override
  void initState() {
    super.initState();
    _router = GoRouter(
      initialLocation: '/splash',
      redirect: (context, state) {
        final auth = ref.read(authControllerProvider);
        final location = state.matchedLocation;

        if (auth.loading) {
          return location == '/splash' ? null : '/splash';
        }
        if (auth.user == null) {
          return location == '/login' || location == '/register'
              ? null
              : '/login';
        }
        if (location == '/login' ||
            location == '/register' ||
            location == '/splash') {
          return auth.user!.isCustomer ? '/pelanggan' : '/kasir';
        }
        if (auth.user!.isCustomer && !location.startsWith('/pelanggan')) {
          return '/pelanggan';
        }
        if (!auth.user!.isCustomer && location.startsWith('/pelanggan')) {
          return '/kasir';
        }
        return null;
      },
      routes: [
        GoRoute(
          path: '/splash',
          builder: (context, state) => const SplashPage(),
        ),
        GoRoute(path: '/login', builder: (context, state) => const LoginPage()),
        GoRoute(
          path: '/register',
          builder: (context, state) => const RegisterPage(),
        ),
        GoRoute(
          path: '/403',
          builder: (context, state) => const ForbiddenPage(),
        ),
        GoRoute(
          path: '/pelanggan/cabang',
          builder: (context, state) => const BranchPickerPage(),
        ),
        GoRoute(
          path: '/pelanggan/keranjang',
          builder: (context, state) => const CustomerCartPage(),
        ),
        GoRoute(
          path: '/pelanggan/rekomendasi',
          builder: (context, state) => const RecommendationPage(),
        ),
        ShellRoute(
          builder: (context, state, child) =>
              CustomerShell(location: state.matchedLocation, child: child),
          routes: [
            GoRoute(
              path: '/pelanggan',
              builder: (context, state) => const CustomerMenuPage(),
            ),
            GoRoute(
              path: '/pelanggan/pesanan',
              builder: (context, state) => const CustomerOrdersPage(),
            ),
            GoRoute(
              path: '/pelanggan/pesanan/:orderId',
              builder: (context, state) =>
                  OrderDetailPage(orderId: state.pathParameters['orderId']!),
            ),
            GoRoute(
              path: '/pelanggan/profil',
              builder: (context, state) => const CustomerProfilePage(),
            ),
          ],
        ),
        ShellRoute(
          builder: (context, state, child) =>
              AppShell(location: state.matchedLocation, child: child),
          routes: [
            GoRoute(
              path: '/kasir',
              builder: (context, state) => const PosPage(),
            ),
            GoRoute(
              path: '/pesanan',
              builder: (context, state) => const OrdersPage(),
            ),
            GoRoute(
              path: '/pesanan/:orderId',
              builder: (context, state) =>
                  OrderDetailPage(orderId: state.pathParameters['orderId']!),
            ),
            GoRoute(
              path: '/transaksi',
              builder: (context, state) => const TransactionsPage(),
            ),
            GoRoute(
              path: '/transaksi/:orderId',
              builder: (context, state) => TransactionDetailPage(
                orderId: state.pathParameters['orderId']!,
              ),
            ),
            GoRoute(
              path: '/transaksi/:orderId/void',
              builder: (context, state) =>
                  VoidRefundPage(orderId: state.pathParameters['orderId']!),
            ),
            GoRoute(
              path: '/shift',
              builder: (context, state) => const WorkforcePage(),
            ),
            GoRoute(
              path: '/sop',
              builder: (context, state) => const KnowledgePage(),
            ),
            GoRoute(
              path: '/profil',
              builder: (context, state) => const StaffProfilePage(),
            ),
            GoRoute(
              path: '/notifikasi',
              builder: (context, state) => const NotificationCenterPage(),
            ),
          ],
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    ref.listen<AuthState>(authControllerProvider, (previous, next) {
      _router.refresh();
    });

    return MaterialApp.router(
      title: 'Geprek Juara',
      debugShowCheckedModeBanner: false,
      theme: buildAppTheme(),
      routerConfig: _router,
    );
  }
}

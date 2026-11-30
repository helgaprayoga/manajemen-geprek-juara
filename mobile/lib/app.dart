import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import 'core/theme.dart';
import 'data/auth_controller.dart';
import 'features/auth/login_page.dart';
import 'features/customer/customer_home_page.dart';
import 'features/knowledge/knowledge_page.dart';
import 'features/orders/orders_page.dart';
import 'features/orders/transactions_page.dart';
import 'features/placeholder/forbidden_page.dart';
import 'features/pos/pos_page.dart';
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
          return location == '/login' ? null : '/login';
        }
        if (location == '/login' || location == '/splash') {
          return auth.user!.isCustomer ? '/pelanggan' : '/kasir';
        }
        if (auth.user!.isCustomer && location != '/pelanggan') {
          return '/pelanggan';
        }
        if (!auth.user!.isCustomer && location == '/pelanggan') {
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
          path: '/pelanggan',
          builder: (context, state) => const CustomerHomePage(),
        ),
        GoRoute(
          path: '/403',
          builder: (context, state) => const ForbiddenPage(),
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
              path: '/transaksi',
              builder: (context, state) => const TransactionsPage(),
            ),
            GoRoute(
              path: '/shift',
              builder: (context, state) => const WorkforcePage(),
            ),
            GoRoute(
              path: '/sop',
              builder: (context, state) => const KnowledgePage(),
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
      title: 'Geprek Juara Kasir',
      debugShowCheckedModeBanner: false,
      theme: buildAppTheme(),
      routerConfig: _router,
    );
  }
}

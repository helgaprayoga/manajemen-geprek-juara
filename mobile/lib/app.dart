import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import 'core/theme.dart';
import 'data/auth_controller.dart';
import 'features/auth/login_page.dart';
import 'features/customer/customer_home_page.dart';
import 'features/dashboard/dashboard_page.dart';
import 'features/placeholder/forbidden_page.dart';
import 'features/placeholder/placeholder_page.dart';
import 'features/pos/pos_page.dart';
import 'features/shell/app_shell.dart';
import 'features/splash/splash_page.dart';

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
          return auth.user!.isCustomer ? '/pelanggan' : '/';
        }
        if (auth.user!.isCustomer && location != '/pelanggan') {
          return '/pelanggan';
        }
        if (!auth.user!.isCustomer && location == '/pelanggan') {
          return '/';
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
        ShellRoute(
          builder: (context, state, child) =>
              AppShell(location: state.matchedLocation, child: child),
          routes: [
            GoRoute(
              path: '/',
              builder: (context, state) => const DashboardPage(),
            ),
            GoRoute(
              path: '/kasir',
              builder: (context, state) => const PosPage(),
            ),
            GoRoute(
              path: '/stok',
              builder: (context, state) => const _PermissionPlaceholder(
                permission: 'org.read',
                title: 'Stok & Bahan',
              ),
            ),
            GoRoute(
              path: '/pesanan',
              builder: (context, state) =>
                  const PlaceholderPage(title: 'Pesanan'),
            ),
            GoRoute(
              path: '/approval',
              builder: (context, state) => const _PermissionPlaceholder(
                permission: 'approvals.read',
                title: 'Approval',
              ),
            ),
            GoRoute(
              path: '/laporan',
              builder: (context, state) => const _PermissionPlaceholder(
                permission: 'reports.read',
                title: 'Laporan',
              ),
            ),
            GoRoute(
              path: '/knowledge',
              builder: (context, state) => const _PermissionPlaceholder(
                permission: 'knowledge.read',
                title: 'Knowledge',
              ),
            ),
            GoRoute(
              path: '/dss',
              builder: (context, state) => const _PermissionPlaceholder(
                permission: 'decision.read',
                title: 'Rekomendasi DSS',
              ),
            ),
            GoRoute(
              path: '/expert',
              builder: (context, state) => const _PermissionPlaceholder(
                permission: 'expert.read',
                title: 'Expert System',
              ),
            ),
            GoRoute(
              path: '/eksekutif',
              builder: (context, state) => const _PermissionPlaceholder(
                permission: 'executive.read',
                title: 'Executive Information System',
              ),
            ),
            GoRoute(
              path: '/pengguna',
              builder: (context, state) => const _PermissionPlaceholder(
                permission: 'users.read',
                title: 'Pengguna & Hak Akses',
              ),
            ),
            GoRoute(
              path: '/pengaturan',
              builder: (context, state) =>
                  const PlaceholderPage(title: 'Pengaturan'),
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

class _PermissionPlaceholder extends ConsumerWidget {
  const _PermissionPlaceholder({required this.permission, required this.title});

  final String permission;
  final String title;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(authControllerProvider).user;
    if (user == null || !user.has(permission)) return const ForbiddenPage();
    return PlaceholderPage(title: title);
  }
}

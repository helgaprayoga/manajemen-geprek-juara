import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../core/theme.dart';
import '../../data/auth_controller.dart';
import '../../models/auth_user.dart';
import '../../widgets/brand_mark.dart';

class _NavItem {
  const _NavItem(this.path, this.label, this.icon, {this.permission});

  final String path;
  final String label;
  final IconData icon;
  final String? permission;
}

const _allNavItems = [
  _NavItem('/', 'Dashboard', Icons.dashboard_outlined),
  _NavItem(
    '/kasir',
    'POS Kasir',
    Icons.point_of_sale_outlined,
    permission: 'org.read',
  ),
  _NavItem(
    '/stok',
    'Stok & Bahan',
    Icons.inventory_2_outlined,
    permission: 'org.read',
  ),
  _NavItem('/pesanan', 'Pesanan', Icons.receipt_long_outlined),
  _NavItem(
    '/approval',
    'Approval',
    Icons.fact_check_outlined,
    permission: 'approvals.read',
  ),
  _NavItem(
    '/laporan',
    'Laporan',
    Icons.bar_chart_outlined,
    permission: 'reports.read',
  ),
  _NavItem(
    '/knowledge',
    'Knowledge',
    Icons.menu_book_outlined,
    permission: 'knowledge.read',
  ),
  _NavItem(
    '/dss',
    'Rekomendasi',
    Icons.auto_awesome_outlined,
    permission: 'decision.read',
  ),
  _NavItem(
    '/expert',
    'Expert',
    Icons.medical_services_outlined,
    permission: 'expert.read',
  ),
  _NavItem(
    '/eksekutif',
    'Eksekutif',
    Icons.workspace_premium_outlined,
    permission: 'executive.read',
  ),
  _NavItem(
    '/pengguna',
    'Pengguna',
    Icons.group_outlined,
    permission: 'users.read',
  ),
  _NavItem('/pengaturan', 'Pengaturan', Icons.settings_outlined),
];

class AppShell extends ConsumerWidget {
  const AppShell({super.key, required this.location, required this.child});

  final String location;
  final Widget child;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(authControllerProvider).user;
    if (user == null) return const SizedBox.shrink();

    final items = _allNavItems
        .where((item) => item.permission == null || user.has(item.permission!))
        .toList(growable: false);
    final width = MediaQuery.sizeOf(context).width;
    final wide = width >= 900;
    final extended = width >= 1200;
    final selectedIndex = _selectedIndex(location, items);

    return Scaffold(
      appBar: AppBar(
        automaticallyImplyLeading: false,
        leading: wide
            ? null
            : Builder(
                builder: (context) => IconButton(
                  tooltip: 'Buka menu',
                  onPressed: () => Scaffold.of(context).openDrawer(),
                  icon: const Icon(Icons.menu),
                ),
              ),
        titleSpacing: wide ? 20 : 0,
        title: Row(
          children: [
            const BrandMark(size: 34),
            const SizedBox(width: 10),
            Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Geprek Juara',
                  style: GoogleFonts.sora(
                    fontSize: 16,
                    fontWeight: FontWeight.w700,
                    color: AppColors.ink,
                  ),
                ),
                const Text(
                  'MANAJEMEN',
                  style: TextStyle(
                    fontSize: 9,
                    letterSpacing: 1.6,
                    fontWeight: FontWeight.w700,
                    color: AppColors.muted,
                  ),
                ),
              ],
            ),
          ],
        ),
        actions: [
          IconButton(
            tooltip: 'Bantuan',
            onPressed: () {},
            icon: const Icon(Icons.help_outline),
          ),
          IconButton(
            tooltip: 'Notifikasi',
            onPressed: () {},
            icon: const Icon(Icons.notifications_none),
          ),
          PopupMenuButton<String>(
            tooltip: 'Akun',
            onSelected: (value) {
              if (value == 'logout') {
                ref.read(authControllerProvider.notifier).logout();
              }
            },
            itemBuilder: (context) => [
              PopupMenuItem<String>(
                enabled: false,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      user.fullName,
                      style: const TextStyle(
                        fontWeight: FontWeight.w700,
                        color: AppColors.ink,
                      ),
                    ),
                    Text(
                      user.roleLabel,
                      style: const TextStyle(
                        fontSize: 11,
                        color: AppColors.muted,
                      ),
                    ),
                  ],
                ),
              ),
              const PopupMenuDivider(),
              const PopupMenuItem<String>(
                value: 'logout',
                child: Row(
                  children: [
                    Icon(Icons.logout, size: 18),
                    SizedBox(width: 8),
                    Text('Keluar'),
                  ],
                ),
              ),
            ],
            child: Padding(
              padding: const EdgeInsets.only(left: 4, right: 12),
              child: CircleAvatar(
                radius: 17,
                backgroundColor: AppColors.brand,
                child: Text(
                  user.initials,
                  style: GoogleFonts.manrope(
                    color: Colors.white,
                    fontWeight: FontWeight.w700,
                    fontSize: 12,
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
      drawer: wide
          ? null
          : Drawer(
              child: SafeArea(
                child: _DrawerContent(
                  items: items,
                  user: user,
                  location: location,
                  onLogout: () =>
                      ref.read(authControllerProvider.notifier).logout(),
                ),
              ),
            ),
      body: Row(
        children: [
          if (wide)
            NavigationRail(
              extended: extended,
              selectedIndex: selectedIndex,
              onDestinationSelected: (index) => context.go(items[index].path),
              labelType: NavigationRailLabelType.none,
              leading: Padding(
                padding: const EdgeInsets.symmetric(vertical: 12),
                child: extended
                    ? Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const BrandMark(size: 36),
                          const SizedBox(width: 10),
                          Text(
                            'Geprek Juara',
                            style: GoogleFonts.sora(
                              fontSize: 14,
                              fontWeight: FontWeight.w700,
                              color: AppColors.ink,
                            ),
                          ),
                        ],
                      )
                    : const BrandMark(size: 36),
              ),
              trailing: Padding(
                padding: const EdgeInsets.only(bottom: 16),
                child: IconButton(
                  tooltip: 'Keluar',
                  onPressed: () =>
                      ref.read(authControllerProvider.notifier).logout(),
                  icon: const Icon(Icons.logout),
                ),
              ),
              destinations: [
                for (final item in items)
                  NavigationRailDestination(
                    icon: Icon(item.icon),
                    selectedIcon: Icon(item.icon, color: AppColors.brand),
                    label: Text(item.label),
                  ),
              ],
            ),
          if (wide) const VerticalDivider(width: 1),
          Expanded(child: child),
        ],
      ),
    );
  }

  int _selectedIndex(String location, List<_NavItem> items) {
    final index = items.indexWhere((item) {
      if (item.path == '/') return location == '/';
      return location == item.path || location.startsWith('${item.path}/');
    });
    return index < 0 ? 0 : index;
  }
}

class _DrawerContent extends StatelessWidget {
  const _DrawerContent({
    required this.items,
    required this.user,
    required this.location,
    required this.onLogout,
  });

  final List<_NavItem> items;
  final AuthUser user;
  final String location;
  final VoidCallback onLogout;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 12),
          child: Row(
            children: [
              const BrandMark(size: 38),
              const SizedBox(width: 10),
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Geprek Juara',
                    style: GoogleFonts.sora(
                      fontSize: 16,
                      fontWeight: FontWeight.w700,
                      color: AppColors.ink,
                    ),
                  ),
                  const Text(
                    'MANAJEMEN',
                    style: TextStyle(
                      fontSize: 9,
                      letterSpacing: 1.6,
                      fontWeight: FontWeight.w700,
                      color: AppColors.muted,
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
        const Divider(),
        Padding(
          padding: const EdgeInsets.all(12),
          child: Row(
            children: [
              CircleAvatar(
                radius: 20,
                backgroundColor: AppColors.brandSoft,
                child: Text(
                  user.initials,
                  style: GoogleFonts.manrope(
                    color: AppColors.brand,
                    fontWeight: FontWeight.w700,
                    fontSize: 13,
                  ),
                ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      user.fullName,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(
                        fontWeight: FontWeight.w700,
                        color: AppColors.ink,
                      ),
                    ),
                    Text(
                      user.roleLabel,
                      style: const TextStyle(
                        fontSize: 11,
                        color: AppColors.muted,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
        const Divider(),
        Expanded(
          child: ListView.builder(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 6),
            itemCount: items.length,
            itemBuilder: (context, index) {
              final item = items[index];
              final selected = location == item.path;
              return ListTile(
                selected: selected,
                selectedTileColor: AppColors.brandSoft,
                selectedColor: AppColors.brand,
                iconColor: selected ? AppColors.brand : AppColors.muted,
                textColor: selected ? AppColors.brand : AppColors.ink2,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(9),
                ),
                leading: Icon(item.icon, size: 20),
                title: Text(
                  item.label,
                  style: TextStyle(
                    fontSize: 13,
                    fontWeight: selected ? FontWeight.w700 : FontWeight.w500,
                  ),
                ),
                onTap: () {
                  final router = GoRouter.of(context);
                  Navigator.pop(context);
                  router.go(item.path);
                },
              );
            },
          ),
        ),
        const Divider(),
        ListTile(
          leading: const Icon(Icons.logout, size: 20),
          title: const Text('Keluar', style: TextStyle(fontSize: 13)),
          onTap: () {
            Navigator.pop(context);
            onLogout();
          },
        ),
        const SizedBox(height: 8),
      ],
    );
  }
}

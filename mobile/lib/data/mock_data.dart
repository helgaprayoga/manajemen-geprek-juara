import '../core/api_client.dart';
import '../models/auth_user.dart';
import '../models/branch.dart';
import '../models/health_status.dart';

class MockSession {
  const MockSession({
    required this.accessToken,
    required this.refreshToken,
    required this.user,
  });

  final String accessToken;
  final String refreshToken;
  final AuthUser user;
}

class MockData {
  static const password = 'Geprek123!';

  static const Map<
    String,
    ({String fullName, List<String> roles, List<String> permissions})
  >
  _accounts = {
    'owner@geprekjuara.test': (
      fullName: 'Owner Demo',
      roles: ['owner'],
      permissions: ['*'],
    ),
    'area.manager@geprekjuara.test': (
      fullName: 'Area Manager Demo',
      roles: ['area_manager'],
      permissions: [
        'org.read',
        'reports.read',
        'approvals.read',
        'knowledge.read',
        'decision.read',
        'expert.read',
        'executive.read',
      ],
    ),
    'kasir@geprekjuara.test': (
      fullName: 'Kasir Demo',
      roles: ['kasir'],
      permissions: ['org.read'],
    ),
    'pelanggan@geprekjuara.test': (
      fullName: 'Pelanggan Demo',
      roles: ['customer'],
      permissions: [],
    ),
  };

  static MockSession login(String email, String password) {
    final normalized = email.toLowerCase().trim();
    final account = _accounts[normalized];
    if (account == null || password != MockData.password) {
      throw const ApiException(
        'Email atau password salah',
        code: 'invalid_credentials',
        statusCode: 401,
      );
    }
    return MockSession(
      accessToken: 'mock-access',
      refreshToken: 'mock-refresh',
      user: _userFrom(normalized, account),
    );
  }

  static AuthUser? me(String? email) {
    if (email == null) return null;
    final normalized = email.toLowerCase().trim();
    final account = _accounts[normalized];
    if (account == null) return null;
    return _userFrom(normalized, account);
  }

  static AuthUser _userFrom(
    String email,
    ({String fullName, List<String> roles, List<String> permissions}) account,
  ) {
    return AuthUser(
      id: _accounts.keys.toList().indexOf(email) + 1,
      email: email,
      fullName: account.fullName,
      roles: account.roles,
      permissions: account.permissions,
      actorType: account.roles.contains('customer') ? 'customer' : 'staff',
    );
  }

  static HealthStatus health() {
    return const HealthStatus(
      status: 'ok',
      databases: {
        'tps': 'ok',
        'oas': 'ok',
        'kms': 'ok',
        'mis': 'ok',
        'dss': 'ok',
        'es': 'ok',
        'eis': 'ok',
      },
    );
  }

  static List<Branch> branches({String? email}) {
    const allBranches = [
      Branch(id: 1, code: 'KMG', name: 'Cabang Kemang', isActive: true),
      Branch(id: 2, code: 'TBT', name: 'Cabang Tebet', isActive: true),
      Branch(id: 3, code: 'DGO', name: 'Cabang Dago', isActive: true),
    ];
    final normalized = email?.toLowerCase().trim();
    if (normalized == 'area.manager@geprekjuara.test') {
      return allBranches
          .where((branch) => branch.id == 1 || branch.id == 2)
          .toList();
    }
    if (normalized == 'kasir@geprekjuara.test') {
      return allBranches.where((branch) => branch.id == 1).toList();
    }
    return allBranches;
  }
}

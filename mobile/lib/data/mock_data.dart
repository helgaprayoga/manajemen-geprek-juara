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

class _MockAccount {
  const _MockAccount({
    required this.fullName,
    required this.password,
    required this.roles,
    required this.permissions,
  });

  final String fullName;
  final String password;
  final List<String> roles;
  final List<String> permissions;
}

class MockData {
  static const password = 'Geprek123!';

  static final Map<String, _MockAccount> _accounts = {
    'owner@geprekjuara.test': const _MockAccount(
      fullName: 'Owner Demo',
      password: password,
      roles: ['owner'],
      permissions: ['*'],
    ),
    'area.manager@geprekjuara.test': const _MockAccount(
      fullName: 'Area Manager Demo',
      password: password,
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
    'kasir@geprekjuara.test': const _MockAccount(
      fullName: 'Kasir Demo',
      password: password,
      roles: ['kasir'],
      permissions: ['org.read'],
    ),
    'pelanggan@geprekjuara.test': const _MockAccount(
      fullName: 'Pelanggan Demo',
      password: password,
      roles: ['customer'],
      permissions: [],
    ),
  };

  static MockSession login(String email, String password) {
    final normalized = email.toLowerCase().trim();
    final account = _accounts[normalized];
    if (account == null || password != account.password) {
      throw const ApiException(
        'Email atau password salah',
        code: 'invalid_credentials',
        statusCode: 401,
      );
    }
    return _sessionFor(normalized, account);
  }

  static MockSession register({
    required String email,
    required String password,
    required String fullName,
    String? phone,
  }) {
    final normalized = email.toLowerCase().trim();
    if (_accounts.containsKey(normalized)) {
      throw const ApiException(
        'Email sudah terdaftar',
        code: 'email_exists',
        statusCode: 409,
      );
    }
    final account = _MockAccount(
      fullName: fullName.trim(),
      password: password,
      roles: const ['customer'],
      permissions: const [],
    );
    _accounts[normalized] = account;
    return _sessionFor(normalized, account);
  }

  static MockSession _sessionFor(String email, _MockAccount account) {
    return MockSession(
      accessToken: 'mock-access',
      refreshToken: 'mock-refresh',
      user: _userFrom(email, account),
    );
  }

  static AuthUser? me(String? email) {
    if (email == null) return null;
    final normalized = email.toLowerCase().trim();
    final account = _accounts[normalized];
    if (account == null) return null;
    return _userFrom(normalized, account);
  }

  static AuthUser _userFrom(String email, _MockAccount account) {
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

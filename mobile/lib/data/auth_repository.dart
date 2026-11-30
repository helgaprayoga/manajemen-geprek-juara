import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/api_client.dart';
import '../core/config.dart';
import '../core/providers.dart';
import '../core/token_storage.dart';
import '../models/auth_user.dart';
import '../models/branch.dart';
import '../models/health_status.dart';
import 'mock_data.dart';

final authRepositoryProvider = Provider<AuthRepository>(
  (ref) => AuthRepository(ref),
);

class AuthRepository {
  AuthRepository(this._ref);

  final Ref _ref;

  ApiClient get _api => _ref.read(apiClientProvider);
  TokenStorage get _storage => _ref.read(tokenStorageProvider);

  Future<AuthUser> login(
    String email,
    String password, {
    required bool customer,
  }) async {
    if (AppConfig.useMock) {
      final session = MockData.login(email, password);
      await _storage.saveTokens(
        access: session.accessToken,
        refresh: session.refreshToken,
      );
      await _storage.saveMockEmail(email.toLowerCase());
      return session.user;
    }

    final data = await _api.post(
      customer ? '/auth/customer/login' : '/auth/staff/login',
      {'email': email, 'password': password},
    );
    return _persistSession(data);
  }

  Future<AuthUser> register({
    required String email,
    required String password,
    required String fullName,
    String? phone,
  }) async {
    if (AppConfig.useMock) {
      final session = MockData.register(
        email: email,
        password: password,
        fullName: fullName,
        phone: phone,
      );
      await _storage.saveTokens(
        access: session.accessToken,
        refresh: session.refreshToken,
      );
      await _storage.saveMockEmail(email.toLowerCase());
      return session.user;
    }

    final data = await _api.post('/auth/customer/register', {
      'email': email,
      'password': password,
      'full_name': fullName,
      if (phone != null && phone.isNotEmpty) 'phone': phone,
    });
    return _persistSession(data);
  }

  Future<AuthUser> _persistSession(Map<String, dynamic> data) async {
    final access = data['access_token'] as String?;
    final refresh = data['refresh_token'] as String?;
    if (access == null || refresh == null) {
      throw const ApiException('Token tidak valid');
    }
    await _storage.saveTokens(access: access, refresh: refresh);

    final user = data['user'];
    if (user is! Map) {
      throw const ApiException('Data user tidak valid');
    }
    return AuthUser.fromJson(
      Map<String, dynamic>.from(user),
      actorType: data['actor_type'] as String?,
    );
  }

  Future<AuthUser?> restore() async {
    if (AppConfig.useMock) {
      final email = await _storage.readMockEmail();
      return MockData.me(email);
    }

    final access = await _storage.readAccess();
    if (access == null || access.isEmpty) return null;

    try {
      final data = await _api.get('/auth/me');
      return AuthUser.fromMe(data);
    } on ApiException {
      await _storage.clear();
      return null;
    }
  }

  Future<void> logout() => _storage.clear();

  Future<HealthStatus> health() async {
    if (AppConfig.useMock) return MockData.health();
    final data = await _api.get('/health');
    return HealthStatus.fromJson(data);
  }

  Future<List<Branch>> branches() async {
    if (AppConfig.useMock) {
      return MockData.branches(email: await _storage.readMockEmail());
    }
    final data = await _api.getList('/branches');
    return data
        .map((item) => Branch.fromJson(Map<String, dynamic>.from(item as Map)))
        .toList(growable: false);
  }

  Future<List<Branch>> publicBranches() async {
    if (AppConfig.useMock) return MockData.branches();
    final data = await _api.getList('/public/branches');
    return data
        .map((item) => Branch.fromJson(Map<String, dynamic>.from(item as Map)))
        .toList(growable: false);
  }
}

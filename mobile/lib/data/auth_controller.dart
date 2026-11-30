import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/api_client.dart';
import '../models/auth_user.dart';
import 'auth_repository.dart';

class AuthState {
  const AuthState({this.loading = true, this.user, this.error});

  final bool loading;
  final AuthUser? user;
  final String? error;

  AuthState copyWith({bool? loading, AuthUser? user, String? error}) {
    return AuthState(
      loading: loading ?? this.loading,
      user: user ?? this.user,
      error: error,
    );
  }
}

class AuthController extends Notifier<AuthState> {
  @override
  AuthState build() {
    Future<void>.microtask(_restore);
    return const AuthState();
  }

  AuthRepository get _repo => ref.read(authRepositoryProvider);

  Future<void> _restore() async {
    try {
      final user = await _repo.restore();
      state = AuthState(loading: false, user: user);
    } catch (_) {
      state = const AuthState(loading: false);
    }
  }

  Future<String?> login(
    String email,
    String password, {
    required bool customer,
  }) async {
    state = AuthState(loading: true, user: state.user);
    try {
      final user = await _repo.login(email, password, customer: customer);
      state = AuthState(loading: false, user: user);
      return null;
    } on ApiException catch (error) {
      state = AuthState(loading: false, error: error.message);
      return error.message;
    } catch (_) {
      state = const AuthState(loading: false, error: 'Gagal masuk. Coba lagi.');
      return state.error;
    }
  }

  Future<String?> register({
    required String email,
    required String password,
    required String fullName,
    String? phone,
  }) async {
    state = AuthState(loading: true, user: state.user);
    try {
      final user = await _repo.register(
        email: email,
        password: password,
        fullName: fullName,
        phone: phone,
      );
      state = AuthState(loading: false, user: user);
      return null;
    } on ApiException catch (error) {
      state = AuthState(loading: false, error: error.message);
      return error.message;
    } catch (_) {
      state = const AuthState(
        loading: false,
        error: 'Gagal mendaftar. Coba lagi.',
      );
      return state.error;
    }
  }

  Future<void> logout() async {
    await _repo.logout();
    state = const AuthState(loading: false);
  }
}

final authControllerProvider = NotifierProvider<AuthController, AuthState>(
  AuthController.new,
);

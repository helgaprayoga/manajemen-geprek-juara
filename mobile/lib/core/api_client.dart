import 'package:dio/dio.dart';

import 'config.dart';
import 'token_storage.dart';

class ApiException implements Exception {
  const ApiException(this.message, {this.code = 'api_error', this.statusCode});

  final String message;
  final String code;
  final int? statusCode;

  @override
  String toString() => message;
}

class ApiClient {
  ApiClient(this._storage)
    : _dio = Dio(
        BaseOptions(
          baseUrl: AppConfig.apiBaseUrl,
          connectTimeout: const Duration(seconds: 10),
          receiveTimeout: const Duration(seconds: 15),
          headers: const {'Accept': 'application/json'},
        ),
      ),
      _refreshDio = Dio(
        BaseOptions(
          baseUrl: AppConfig.apiBaseUrl,
          connectTimeout: const Duration(seconds: 10),
          receiveTimeout: const Duration(seconds: 15),
          headers: const {'Accept': 'application/json'},
        ),
      ) {
    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final token = await _storage.readAccess();
          if (token != null && token.isNotEmpty) {
            options.headers['Authorization'] = 'Bearer $token';
          }
          handler.next(options);
        },
        onError: (error, handler) async {
          final options = error.requestOptions;
          final isRefreshRequest = options.path.endsWith('/auth/refresh');
          final isLoginRequest = options.path.endsWith('/auth/staff/login');
          final alreadyRetried = options.extra['retried'] == true;

          if (error.response?.statusCode != 401 ||
              isRefreshRequest ||
              isLoginRequest ||
              alreadyRetried) {
            handler.next(error);
            return;
          }

          try {
            final refreshed = await _refreshAccessToken();
            if (!refreshed) {
              await _storage.clear();
              handler.next(error);
              return;
            }

            final access = await _storage.readAccess();
            options.extra['retried'] = true;
            if (access != null) {
              options.headers['Authorization'] = 'Bearer $access';
            }
            final response = await _dio.fetch<dynamic>(options);
            handler.resolve(response);
          } on DioException catch (refreshError) {
            await _storage.clear();
            handler.next(refreshError);
          } catch (_) {
            handler.next(error);
          }
        },
      ),
    );
  }

  final Dio _dio;
  final Dio _refreshDio;
  final TokenStorage _storage;
  Future<bool>? _refreshing;

  Future<bool> _refreshAccessToken() async {
    final pending = _refreshing;
    if (pending != null) return pending;

    final refresh = _performRefresh();
    _refreshing = refresh;
    try {
      return await refresh;
    } finally {
      _refreshing = null;
    }
  }

  Future<bool> _performRefresh() async {
    final refresh = await _storage.readRefresh();
    if (refresh == null || refresh.isEmpty) return false;

    try {
      final response = await _refreshDio.post<dynamic>(
        '/auth/refresh',
        options: Options(headers: {'Authorization': 'Bearer $refresh'}),
      );
      if (response.data is! Map) return false;
      final data = Map<String, dynamic>.from(response.data as Map);
      final access = data['access_token'] as String?;
      final nextRefresh = data['refresh_token'] as String?;
      if (access == null || nextRefresh == null) return false;
      await _storage.saveTokens(access: access, refresh: nextRefresh);
      return true;
    } on DioException {
      return false;
    }
  }

  Future<Map<String, dynamic>> get(String path) async {
    final data = await _run(() => _dio.get<dynamic>(path));
    return _asMap(data);
  }

  Future<List<dynamic>> getList(String path) async {
    final data = await _run(() => _dio.get<dynamic>(path));
    if (data is List) return data;
    throw const ApiException('Format respons tidak valid');
  }

  Future<Map<String, dynamic>> post(
    String path,
    Map<String, dynamic> body,
  ) async {
    final data = await _run(() => _dio.post<dynamic>(path, data: body));
    return _asMap(data);
  }

  Future<dynamic> _run(Future<Response<dynamic>> Function() request) async {
    try {
      final response = await request();
      return response.data;
    } on DioException catch (error) {
      final data = error.response?.data;
      if (data is Map && data['error'] is Map) {
        final payload = Map<String, dynamic>.from(data['error'] as Map);
        throw ApiException(
          payload['message']?.toString() ?? 'Permintaan gagal',
          code: payload['code']?.toString() ?? 'api_error',
          statusCode: error.response?.statusCode,
        );
      }
      throw ApiException(
        error.response?.statusCode == null
            ? 'Tidak dapat terhubung ke server'
            : 'Permintaan gagal (${error.response?.statusCode})',
        code: 'network_error',
        statusCode: error.response?.statusCode,
      );
    }
  }

  Map<String, dynamic> _asMap(dynamic data) {
    if (data is Map<String, dynamic>) return data;
    if (data is Map) return Map<String, dynamic>.from(data);
    throw const ApiException('Format respons tidak valid');
  }
}

class AppConfig {
  static const apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:5000/api/v1',
  );

  static const useMock = bool.fromEnvironment('USE_MOCK', defaultValue: false);
}

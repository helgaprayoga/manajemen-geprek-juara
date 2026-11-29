class HealthStatus {
  const HealthStatus({required this.status, required this.databases});

  final String status;
  final Map<String, String> databases;

  bool get isOk => status == 'ok';

  factory HealthStatus.fromJson(Map<String, dynamic> json) {
    final raw = json['databases'];
    final databases = <String, String>{};
    if (raw is Map) {
      raw.forEach((key, value) {
        databases[key.toString()] = value.toString();
      });
    }
    return HealthStatus(
      status: json['status'] as String? ?? 'unknown',
      databases: databases,
    );
  }
}

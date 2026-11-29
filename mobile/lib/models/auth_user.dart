class AuthUser {
  const AuthUser({
    required this.id,
    required this.email,
    required this.fullName,
    required this.roles,
    required this.permissions,
    this.actorType = 'staff',
  });

  final int id;
  final String email;
  final String fullName;
  final List<String> roles;
  final List<String> permissions;
  final String actorType;

  bool get isCustomer => actorType == 'customer';

  bool get isOwner => permissions.contains('*');

  bool has(String permission) => isOwner || permissions.contains(permission);

  String get initials {
    final parts = fullName
        .trim()
        .split(RegExp(r'\s+'))
        .where((part) => part.isNotEmpty);
    if (parts.isEmpty) return 'GJ';
    return parts.take(2).map((part) => part[0].toUpperCase()).join();
  }

  String get roleLabel {
    if (roles.isEmpty) return 'Pengguna';
    const labels = {
      'owner': 'Owner',
      'admin_pusat': 'Admin Pusat',
      'finance': 'Finance',
      'procurement': 'Procurement',
      'gudang_pusat': 'Gudang Pusat',
      'area_manager': 'Area Manager',
      'store_manager': 'Store Manager',
      'staf_gudang': 'Staf Gudang',
      'kasir': 'Kasir',
      'customer': 'Pelanggan',
    };
    return roles.map((role) => labels[role] ?? role).join(', ');
  }

  factory AuthUser.fromJson(Map<String, dynamic> json, {String? actorType}) {
    return AuthUser(
      id: (json['id'] as num?)?.toInt() ?? 0,
      email: json['email'] as String? ?? '',
      fullName:
          json['full_name'] as String? ??
          json['email'] as String? ??
          'Pengguna',
      roles: _stringList(json['roles']),
      permissions: _stringList(json['permissions']),
      actorType: actorType ?? json['actor_type'] as String? ?? 'staff',
    );
  }

  factory AuthUser.fromMe(Map<String, dynamic> json) {
    return AuthUser(
      id:
          (json['user_id'] as num?)?.toInt() ??
          (json['customer_id'] as num?)?.toInt() ??
          0,
      email: json['email'] as String? ?? '',
      fullName:
          json['full_name'] as String? ??
          json['email'] as String? ??
          'Pengguna',
      roles: _stringList(json['roles']),
      permissions: _stringList(json['permissions']),
      actorType: json['actor_type'] as String? ?? 'staff',
    );
  }

  static List<String> _stringList(Object? value) {
    if (value is! List) return const [];
    return value.map((item) => item.toString()).toList(growable: false);
  }
}

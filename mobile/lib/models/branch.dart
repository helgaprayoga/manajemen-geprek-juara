class Branch {
  const Branch({
    required this.id,
    required this.code,
    required this.name,
    required this.isActive,
  });

  final int id;
  final String code;
  final String name;
  final bool isActive;

  factory Branch.fromJson(Map<String, dynamic> json) {
    return Branch(
      id: (json['id'] as num?)?.toInt() ?? 0,
      code: json['code'] as String? ?? '-',
      name: json['name'] as String? ?? 'Cabang',
      isActive: json['is_active'] as bool? ?? true,
    );
  }
}

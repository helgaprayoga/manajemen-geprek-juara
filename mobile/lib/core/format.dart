String formatRupiah(int value) {
  final negative = value < 0;
  final digits = value.abs().toString();
  final groups = <String>[];
  for (var end = digits.length; end > 0; end -= 3) {
    final start = (end - 3).clamp(0, end);
    groups.insert(0, digits.substring(start, end));
  }
  return '${negative ? '-' : ''}Rp ${groups.join('.')}';
}

String formatTime(DateTime value) {
  final hour = value.hour.toString().padLeft(2, '0');
  final minute = value.minute.toString().padLeft(2, '0');
  return '$hour.$minute WIB';
}

String formatDateTime(DateTime value) =>
    '${value.day}/${value.month}/${value.year} ${formatTime(value)}';

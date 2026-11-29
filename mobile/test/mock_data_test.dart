import 'package:flutter_test/flutter_test.dart';
import 'package:geprekjuara_mobile/core/api_client.dart';
import 'package:geprekjuara_mobile/data/mock_data.dart';

void main() {
  group('MockData.login', () {
    test('owner demo berhasil dan punya akses penuh', () {
      final session = MockData.login('owner@geprekjuara.test', 'Geprek123!');

      expect(session.user.email, 'owner@geprekjuara.test');
      expect(session.user.roles, contains('owner'));
      expect(session.user.permissions, contains('*'));
      expect(session.user.has('users.read'), isTrue);
    });

    test('kasir hanya mendapat izin baca organisasi', () {
      final session = MockData.login('kasir@geprekjuara.test', 'Geprek123!');

      expect(session.user.roles, contains('kasir'));
      expect(session.user.has('org.read'), isTrue);
      expect(session.user.has('users.read'), isFalse);
    });

    test('cabang demo dibatasi sesuai cakupan akun', () {
      expect(
        MockData.branches(
          email: 'area.manager@geprekjuara.test',
        ).map((branch) => branch.code),
        ['KMG', 'TBT'],
      );
      expect(
        MockData.branches(
          email: 'kasir@geprekjuara.test',
        ).map((branch) => branch.code),
        ['KMG'],
      );
    });

    test('password salah ditolak', () {
      expect(
        () => MockData.login('owner@geprekjuara.test', 'salah'),
        throwsA(isA<ApiException>()),
      );
    });
  });
}

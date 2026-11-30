import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:geprekjuara_mobile/features/pos/pos_page.dart';
import 'package:geprekjuara_mobile/models/branch.dart';

void main() {
  testWidgets('layout grid dan appbar tidak overflow', (tester) async {
    tester.view.physicalSize = const Size(1080, 2400);
    tester.view.devicePixelRatio = 3;
    addTearDown(tester.view.reset);

    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          posBranchProvider.overrideWith(
            (ref) async => const Branch(
              id: 1,
              code: 'KMG',
              name: 'Cabang Kemang',
              isActive: true,
            ),
          ),
        ],
        child: const MaterialApp(home: PosPage()),
      ),
    );
    await tester.pumpAndSettle();

    final cards = find.byType(Card);
    expect(cards, findsWidgets);
    final first = tester.getRect(cards.at(0));
    final second = tester.getRect(cards.at(1));
    debugPrint('screen=${tester.view.physicalSize / 3}');
    debugPrint('first=$first');
    debugPrint('second=$second');
    expect(first.left, closeTo(16 + 4, 1));
    expect(second.right, closeTo(360 - 16 - 4, 1));

    final texts = find.text('Ayam Geprek Original');
    debugPrint('name=${tester.getRect(texts)}');
    final icon = find.byIcon(Icons.restaurant_outlined).first;
    debugPrint('icon=${tester.getRect(icon)}');
  });
}

import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'package:geprekjuara_mobile/features/pos/pos_controller.dart';

void main() {
  test('POS menghitung jumlah dan total keranjang', () {
    final container = ProviderContainer();
    addTearDown(container.dispose);
    final controller = container.read(posControllerProvider.notifier);

    controller.add(demoMenu.first);
    controller.add(demoMenu.first);
    controller.add(demoMenu[4]);

    final state = container.read(posControllerProvider);
    expect(state.totalItems, 3);
    expect(state.subtotal, 41000);
  });

  test('POS memfilter menu berdasarkan kategori dan pencarian', () {
    final container = ProviderContainer();
    addTearDown(container.dispose);
    final controller = container.read(posControllerProvider.notifier);

    controller.setCategory('Minuman');
    expect(
      controller.filteredMenu.every((item) => item.category == 'Minuman'),
      isTrue,
    );
    controller.setQuery('teh');
    expect(
      controller.filteredMenu.map((item) => item.name),
      contains('Es Teh Manis'),
    );
  });
}

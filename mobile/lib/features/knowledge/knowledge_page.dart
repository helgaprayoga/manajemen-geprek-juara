import 'package:flutter/material.dart';

import '../../core/theme.dart';

class _Article {
  const _Article({
    required this.title,
    required this.category,
    required this.summary,
    required this.body,
  });

  final String title;
  final String category;
  final String summary;
  final String body;
}

const _articles = [
  _Article(
    title: 'SOP membuka kasir pagi',
    category: 'SOP',
    summary: 'Langkah wajib sebelum menerima pesanan pertama.',
    body:
        '1. Nyalakan printer thermal dan pastikan kertas cukup.\n'
        '2. Buka aplikasi kasir dan login dengan akun kasir cabang.\n'
        '3. Periksa ketersediaan menu; tandai menu yang habis.\n'
        '4. Hitung modal kas awal dan catat di buku kas.\n'
        '5. Pastikan area kasir bersih sebelum jam buka.',
  ),
  _Article(
    title: 'SOP menutup kasir',
    category: 'SOP',
    summary: 'Rekonsiliasi kas dan penutupan shift.',
    body:
        '1. Selesaikan semua pesanan yang masih berjalan.\n'
        '2. Cetak rekap transaksi hari ini dari menu Transaksi.\n'
        '3. Hitung uang tunai dan bandingkan dengan total sistem.\n'
        '4. Ajukan void bila ada selisih yang perlu approval.\n'
        '5. Absen pulang dan serahkan kunci kasir ke shift berikutnya.',
  ),
  _Article(
    title: 'Cara menangani pesanan pelanggan',
    category: 'SOP',
    summary: 'Alur konfirmasi hingga pesanan selesai.',
    body:
        'Pesanan pelanggan masuk dengan status Menunggu. Buka menu Pesanan Masuk, lalu:\n'
        '- Konfirmasi bila menu tersedia.\n'
        '- Tolak dengan alasan bila menu habis, misalnya "Ayam habis".\n'
        '- Setelah pembayaran, tandai Siap saat pesanan siap diambil.\n'
        '- Tandai Selesai setelah pesanan diserahkan.',
  ),
  _Article(
    title: 'Kapan void atau refund diajukan?',
    category: 'FAQ',
    summary: 'Ketentuan pembatalan transaksi.',
    body:
        'Void diajukan bila transaksi sudah tercatat tetapi pesanan dibatalkan, misalnya salah input atau pelanggan membatalkan sebelum pesanan disajikan. '
        'Void dan refund memerlukan approval Store Manager. Selalu cantumkan alasan yang jelas pada form pengajuan.',
  ),
  _Article(
    title: 'Bagaimana bila printer tidak menyala?',
    category: 'FAQ',
    summary: 'Fallback pratinjau tiket dan struk.',
    body:
        'Jika printer thermal tidak tersedia, gunakan pratinjau tiket dapur dan struk pada layar. '
        'Tunjukkan pratinjau struk ke pelanggan dan catat nomor pesanan. Laporkan kendala printer ke Store Manager agar segera diperbaiki.',
  ),
  _Article(
    title: 'Aturan penerimaan QRIS',
    category: 'FAQ',
    summary: 'Pencatatan pembayaran QRIS manual.',
    body:
        'Pembayaran QRIS dicatat manual oleh kasir setelah pelanggan menunjukkan bukti transfer. '
        'Pastikan nominal sesuai total pesanan sebelum menekan tombol bayar. '
        'Simpan bukti pembayaran bila diperlukan untuk rekonsiliasi.',
  ),
];

class KnowledgePage extends StatefulWidget {
  const KnowledgePage({super.key});

  @override
  State<KnowledgePage> createState() => _KnowledgePageState();
}

class _KnowledgePageState extends State<KnowledgePage> {
  String _category = 'Semua';

  @override
  Widget build(BuildContext context) {
    final categories = ['Semua', ..._articles.map((a) => a.category).toSet()];
    final items = _articles
        .where((a) => _category == 'Semua' || a.category == _category)
        .toList();

    return Scaffold(
      appBar: AppBar(title: const Text('SOP & FAQ')),
      body: Column(
        children: [
          SizedBox(
            height: 52,
            child: ListView.separated(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
              scrollDirection: Axis.horizontal,
              itemCount: categories.length,
              separatorBuilder: (_, _) => const SizedBox(width: 8),
              itemBuilder: (context, index) {
                final category = categories[index];
                return ChoiceChip(
                  label: Text(category),
                  selected: _category == category,
                  onSelected: (_) => setState(() => _category = category),
                );
              },
            ),
          ),
          Expanded(
            child: ListView.separated(
              padding: const EdgeInsets.all(16),
              itemCount: items.length,
              separatorBuilder: (_, _) => const SizedBox(height: 10),
              itemBuilder: (context, index) {
                final article = items[index];
                return InkWell(
                  borderRadius: BorderRadius.circular(14),
                  onTap: () => Navigator.push(
                    context,
                    MaterialPageRoute(
                      builder: (_) => _ArticlePage(article: article),
                    ),
                  ),
                  child: Container(
                    padding: const EdgeInsets.all(14),
                    decoration: BoxDecoration(
                      color: AppColors.surface,
                      borderRadius: BorderRadius.circular(14),
                      border: Border.all(color: AppColors.border),
                    ),
                    child: Row(
                      children: [
                        Container(
                          width: 40,
                          height: 40,
                          decoration: BoxDecoration(
                            color: AppColors.brandSoft,
                            borderRadius: BorderRadius.circular(10),
                          ),
                          child: Icon(
                            article.category == 'SOP'
                                ? Icons.menu_book_outlined
                                : Icons.help_outline,
                            color: AppColors.brand,
                            size: 20,
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                article.title,
                                style: const TextStyle(
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                              const SizedBox(height: 2),
                              Text(
                                article.summary,
                                style: const TextStyle(
                                  fontSize: 11,
                                  color: AppColors.muted,
                                ),
                              ),
                            ],
                          ),
                        ),
                        const Icon(Icons.chevron_right, color: AppColors.muted),
                      ],
                    ),
                  ),
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}

class _ArticlePage extends StatelessWidget {
  const _ArticlePage({required this.article});

  final _Article article;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(article.category)),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          Text(
            article.title,
            style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 6),
          Text(
            article.summary,
            style: const TextStyle(fontSize: 12, color: AppColors.muted),
          ),
          const Divider(height: 28),
          Text(article.body, style: const TextStyle(fontSize: 14, height: 1.6)),
        ],
      ),
    );
  }
}

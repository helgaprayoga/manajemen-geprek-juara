# Geprek Juara Mobile

Flutter app with Riverpod, Dio, go_router, and secure token storage.

## Menjalankan di HP melalui Wireless debugging

Start MySQL di Laragon atau XAMPP, jalankan backend dari folder `backend` dengan `python wsgi.py`, dan hubungkan HP serta komputer ke Wi-Fi yang sama. Gunakan IPv4 Wi-Fi komputer sebagai alamat API:

```powershell
flutter pub get
flutter run --dart-define=API_BASE_URL=http://192.168.1.23:5000/api/v1
```

Ganti IP contoh dengan hasil `ipconfig` pada komputer. Pastikan HP terlihat di `flutter devices` dan Windows Firewall mengizinkan Python pada port `5000` untuk jaringan Private. Jika lebih dari satu device tersambung, tambahkan `-d DEVICE_ID`.

Untuk Android emulator, gunakan `http://10.0.2.2:5000/api/v1`. HP fisik memakai IP Wi-Fi komputer, bukan `localhost`, `127.0.0.1`, atau `10.0.2.2`.

Mode fixture tanpa backend:

```powershell
flutter run --dart-define=USE_MOCK=true
```

Password demo: `Geprek123!`.

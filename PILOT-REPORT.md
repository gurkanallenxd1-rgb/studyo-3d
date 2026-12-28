# STÜDYO — GitHub Actions 360p pilot sonucu (29.12.2026, Türkiye)

- Ödeme yöntemi bulunmadığı hesap sahibi tarafından bildirildi. [GitHub resmi Actions kota kuralı](https://docs.github.com/en/billing/concepts/product-billing/github-actions): geçerli ödeme yöntemi olmadığında dahil işlem tükendiğinde işlem engellenir.
- Depo private; standart ubuntu-24.04, iki tek-seferlik deneme, her deneme 20 dakika tavan. Ücretli runner, ödeme yöntemi ekleme veya ücretli API işlemi yapılmadı. Gerçek hesap kullanım raporu için panelde Plan Read token bağlantısı gerekir.
- [İlk deneme](https://github.com/gurkanallenxd1-rgb/studyo-3d/actions/runs/52385938369): bağımlılık kurulumu ve test geçmesine rağmen Blender paketinde NumPy eksik olduğundan render başarısız. Ana motorda ağız animasyonu hesabı standart Python kütüphanesiyle düzeltildi.
- [Düzeltilmiş deneme](https://github.com/gurkanallenxd1-rgb/studyo-3d/actions/runs/52386365577): SUCCESS, 3 sahne oluşturma, 6 Python test, tam FFmpeg decode ve artifact upload başarılı.
- Artifact 18087228314: 1,898,133 bayt, SHA256 db8a05278ecbc5ebd5871f1e71eb483eb67d00fb4796677b70298a5c0c79ecec; indirilen ZIP özeti eşleşti.
- MP4: 360×640, 30.000 sn, 720 kare, H.264 + AAC, 1,871,484 bayt, SHA256 5e779c43cba5481bde6fb6d6dd584f4bcca38d67804d13deb73c3a73c37945e3. İndirilen dosya ayrıca FFprobe/tam decode ile kontrol edildi.
- 1080p tam video yerel geliştirme ortamında daha önce doğrulandı; GitHub Actions üzerinde henüz 1080p test çalıştırılmadı. Üretim paneli 360p pilot sonucunu doğrulayıp 720/1080p isteklerini etkinleştirir.
- Kullanıcı iPhone üzerinden tokenı kendi özel STÜDYO sunucu kasasına kaydetmeli, aylık ödeme yöntemi yok beyanı ve gerçek kota kontrolü başarılı olmalı. Gemini Free Tier kontrolü bağımsız kilitli kalır.

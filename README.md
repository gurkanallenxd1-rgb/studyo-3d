# STÜDYO Aşama 6 — 3D Animation Engine pilot

Özel GitHub deposu, standart `ubuntu-24.04` çalıştırıcı, Blender headless Workbench, FFmpeg, eSpeak NG Türkçe TTS. Fiziksel bilgisayar gerekmez. Önce 360p pilot, sonra 720/1080. 9:16, 16:9, 1:1. 15/30/60/90 sn. 12 fps gerçek 3D animasyon, 24 fps MP4 (kare tekrarı).

## Güvenlik / 0 USD

GitHub Free: özel depolar için aylık 12 USD karşılığı dahil işlem, 500 MB Actions/Packages artifact depolama. Standart Linux $0.006/dk karşılığı; ~2000 dk. Geçerli ödeme yöntemi bulunmuyorsa dahil işlem kotası tükendiğinde GitHub kullanımı engeller ([resmi belge](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). Banka kartı eklenmesi gerekmez. Bu modda kart eklemeyin; ekleyecekseniz önce panelde yetkiyi kapatın.

iPhone üzerinden özel depo bağlantısı için **fine-grained PAT**, sadece bu özel depo; Actions Read/Write, Contents Read, Variables Read/Write, Account → Plan Read. Anahtarı sohbete, kaynak koda, localStorage veya workflow input'a koymayın; yalnız özel panelin sunucu kasasına girin. Panelde ödeme yöntemi bulunmadığını her UTC ayı doğrulayın. Sunucu özel repo sahibi erişimini ve gerçek hesap kullanım raporunu denetler, 12 USD dahil miktara karşı brüt kullanımın tamamını sayar, 2 USD eşdeğeri güvenlik payı bırakır. Kartın varlığını API ile okumaz; sahibinin beyanı + GitHub'ın ödeme yöntemi olmayan hesapta sağladığı aşım engeli esas alınır. Rapor alınamazsa üretim kilitlidir. Repo değişkeni STUDYO_ZERO_BUDGET_VERIFIED yalnız başarıyla kontrol sonrası NO_CARD:YYYY-MM olur; workflow güncel ayı tekrar denetler. Varsayılan veya eski ayda iş başlamaz. Yetkiyi kapatma panel kaydını ve workflow değişkenini siler. 20 dakikalık standart runner, ücretli fallback yok; artifact 1 gün ve 24 MiB tavan.


## Yerel test yalnız geliştirici içindir

`python3 -m unittest discover -s tests -v`
`python3 studyo3d/produce.py --story examples/friends.json --out output --resolution 360 --music assets/score.m4a`

## Gerçek özellikler ve sınırlar

8 programatik mekân; 2 özelleştirilebilir basit stilize karakter; renkler değişebilir, yürüme/koşma/konuşma/el hareketi/oturma temel animasyonları. Ses genliğine göre ağız açıklığı, fonem/viseme doğrulaması değildir. Workbench stüdyo ışığı/gölge/kavite; fotogerçekçi değil. 400 nesne ve 20 yüz ifadesi tamamlanmadı. Aynı müzik yatağı orijinaldir; daha uzun videolarda tekrarlanır. Kalite kontrolü teknik (codec, çözünürlük, süre, tam decode); otomatik estetik değerlendirme değil. Kullanıcının Gemini anahtarı yoksa örnek senaryo kullanılabilir; diğer konularda onaylı JSON düzenleyin. Ücretsiz Gemini proje ve kota doğrulaması olmadan çağrı yapılmaz.

## Varlıklar / lisans

- Blender script ile özgün üretilen geometriler: harici 3D model, doku ya da markalı nesne yok.
- `assets/score.m4a`: bu proje için üretilmiş özgün enstrümantal müzik; başka şarkı taklidi değil.
- eSpeak NG açık kaynak GPL-3.0-or-later; kurulumda sistem paketleri kullanılır, üçüncü taraf programın kaynak kodu bu depoya kopyalanmaz. Ses sentezi robotik olabilir; ticari video için başkasına ait sesi taklit etmez.
- Blender, FFmpeg, eSpeak NG ve DejaVu yazı tipi bağımlılıklarının kendi ayrı lisansları geçerlidir.

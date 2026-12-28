# STÜDYO Aşama 6 — 3D Animation Engine pilot

Özel GitHub deposu, standart `ubuntu-24.04` çalıştırıcı, Blender headless Workbench, FFmpeg, eSpeak NG Türkçe TTS. Fiziksel bilgisayar gerekmez. Önce 360p pilot, sonra 720/1080. 9:16, 16:9, 1:1. 15/30/60/90 sn. 12 fps gerçek 3D animasyon, 24 fps MP4 (kare tekrarı).

## Güvenlik / 0 USD

GitHub **Billing & licensing → Budgets and alerts** sayfasında Actions için **0 USD** harcama bütçesi ve aşımda durdurma aktif olmalıdır. Ücretsiz dahil kullanım tükenince durdurulmalıdır. Ödeme yöntemi yoksa GitHub dahil kullanım tüketildiğinde ücretli kullanımı engeller. Depoyu private tutun. Ücretli runner, self-hosted, abonelik veya ücretli API yok. `STUDYO_ZERO_BUDGET_VERIFIED` repository variable yalnızca gerçek sağlayıcı bütçe koruması doğrulandıktan sonra `yes` yapılmalı. Varsayılan boşsa iş başlamaz. Kullanım raporu için GitHub fine-grained PAT: yalnız bu özel depo; Actions Read/Write, Contents Read, Variables Read, Plan Read. Anahtarı sohbet, kaynak kod, localStorage ya da workflow input'a koymayın; özel panelin sunucu kasasını kullanın. Sunucu ayrıca aylık bütçe doğrulama kaydı ve kalan dahil kullanım kontrolü olmadan dispatch yapmaz. GitHub kişisel hesap bütçe API'si desteklenmediği için sağlayıcı hard stop manuel doğrulanmalıdır. Artifakt 1 gün saklanır; 24 MiB tavan.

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

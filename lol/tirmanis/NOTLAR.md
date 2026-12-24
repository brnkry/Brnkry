# Tırmanış (LoL 2027 derecelisi): kodla yapılan sinematik

Hazır sinematik ve yapay zeka görüntüsü yok. Dağ, bulut, ışık, armaların kırılması ve ses kodla üretilir. Armalar Riot'un lig armaları (CommunityDragon).
Kanal adı ve logo yok (Boran kanal adını değiştirecek).

Çalıştırma (build/ içinde): `npm i`, `python3 terrain.py onizleme.jpg` (dağ), `python3 route.py` (patika), `node render.js KLASOR all 4 0..3` (4 süreç, 24 fps kareler), `python3 audio.py KLASOR` (ses).
- film.js: kamera, zamanlama, yazılar. scene.js: 3 boyutlu sahne ve renk. audio.py: efektler; müzikler lol/hikaye/yasuo/ses içinden.

Kaynak (18 Aralık 2026): https://www.leagueoflegends.com/en-us/news/dev/dev-ranked-rush

Boran kuralı (23 Aralık): sırayla gelen yazı, harf harf beliren efekt yok. Tek yazı en sondaki TIRMANIŞ (font Archivo geniş, A harfi zirvenin arkasında, yeri sabit). Render onaydan sonra.

## Ses, 2. sürüm
- Kullanıcı kodla üretilen efektleri beğenmedi ("claude sesleri"). `build/audio2.py` kullanılır, `audio.py` eski sürümdür.
- Efektler `ses/` içinde: ElevenLabs eleven_text_to_sound_v3, 10 ses, 500 kredi (24 Aralık 2026, ücretsiz plan hesabı).
- Ücretsiz planda ticari kullanım hakkı belirsiz: gelir getiren yayından önce ücretli plan gerekir ya da sesler serbest lisanslı kayıtlarla değiştirilir.
- Ücretsiz planda dakikada yaklaşık 5 üretim sınırı var.

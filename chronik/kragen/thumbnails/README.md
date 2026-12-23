**ONAYLI FİNAL: Kragen_FINAL.jpg ve Kragen_FINAL_2.jpg (= Kragen_Ruinen_Nah_1/2). Kapaktaki asker Gefreiter; yorum ve anket metinleri buna göre.**

**EN GÜNCEL: Kragen_Ruinen_Nah_1/2.** Boran'ın gönderdiği renkli er fotoğrafı (`gorsel/kapak/er_farbe.jpg`), yakın kadraj, yaka şeritleri parlatıldı. Komut: `VURGU=<yaka çokgenleri, kesim pikseli> XS=1430 python3 kapak4.py er_ausgeschnitten.png leipzig_ruinen_178.png gorsel/kapak anton.woff OUT.jpg 1.592 -238 -960 1228 1185 "WAS BEDEUTET" "DAS?"`; çokgenler (1125 px genişlikte, x1.288): sol (418,986)(408,1012)(409,1030)(432,1105)(465,1066)(425,1003), sağ (677,981)(702,1015)(667,1102)(625,1072)(660,1005).

**YENİ YÖN: Kragen_Ruinen_1/2/3** (Boran 3D'den vazgeçti; örnek videodaki gibi yanan yıkıntı ama tamamı gerçek görüntü). `kod/kapak4.py`, kesim `kod/kapak4_kes.py` (ISNet).
Kaynaklar (kamu malı): yıkıntı = Leipzig, 21.06.1945, US Army, archive.org ADC-4815a (NAID 18616), 178. ve 25. saniye; ateş = To the Shores of Iwo Jima, 1945, archive.org ToTheShoresOfIwoJima; askerler = Fotothek ve Krammer portreleri (renklendirilmiş). Kıvılcım, kağıt ve ok çizim. Şapkadaki gamalı haç küçük daireyle bulanık.

Yeni font turu (Boran görselle uyumlu font istedi): `Kragen_FINAL_Schablone_1/2` (Saira Stencil One, askeri şablon) ve `Kragen_FINAL_Plakat_1/2` (Anton, afiş, `GEN=1.16`). Renk: kırık gümüş yazı, koyu tuğla kırmızısı. Seçim bekleniyor.

# Kapak ve başlık adayları (Boran'ın seçimi bekleniyor)
**SON: Kragen_FINAL ve Kragen_FINAL_2 (3D yazı ve ok; `kod/kapak3d_yazi.mjs`, `kod/kapak3d_birlestir.py`).** Aşağıdakiler ara turlar.

**Önceki adaylar: Kragen_5 (WAS BEDEUTET DAS?) ve Kragen_6 (WAS BEDEUTEN DIESE STREIFEN?).** Boran'ın isteği: arka plan savaş, gözlüklü Feldwebel, armalar önde ve onun renkli fotoğrafından. Arka plan: fotoğrafın kendi siperi + San Pietro (US Army Signal Corps, 1943, gemeinfrei) dumanı ve savaş alanı. Üretim: `kod/kapak3_katman.py ASSET_DIR GORSEL_DIR OUT W1|W2`, sonra `kod/kapak2_yazi.mjs`.
Büyük konturlu ok: buz mavisi varsayılan, başka renk için `OK='#e5261f'` ortam değişkeni.
Kırmızı sürümler (Boran istedi): Kragen_7 (önerilen, beyaz yazı kırmızı kutuda, ok beyaz konturlu; R3) ve Kragen_8 (düz kırmızı yazı; R1). Kontrast (gri zeminde): beyaz 11.4, mavi 7.0, düz kırmızı 3.0; kırmızı kutuda beyaz 4.9. Hedef en az 4.5.
Kragen_1 ile 4 önceki tur, Boran istemedi.

| Kapak | Yazı | Eşleşen başlık |
|---|---|---|
| Kragen_1 (önerilen) | GLEICHE STREIFEN / ANDERER RANG | Woran man den Dienstgrad deutscher Soldaten WIRKLICH erkennt |
| Kragen_2 | KEIN RANG | Warum deutsche Soldaten zwei Streifen am Kragen trugen |
| Kragen_3 | WER BEFIEHLT? | Zwei Streifen am Kragen: Das Zeichen der Garde von 1814 |
| Kragen_4 | WELCHER RANG? | Altes Foto in Uniform: Was der Kragen WIRKLICH verrät |

`taslak_okla/`: örnek videoya benzeyen ilk deneme, kullanılmıyor (Boran kendi üslubumuzu istedi).
Üslup: filmin görünümü (siyah beyaz, yalnızca armalar renkli, buz mavisi, Saira Condensed), bant ve kırmızı ok yok.
Fotoğraflar: Deutsche Fotothek / SLUB Dresden, Public Domain Mark. Göğüs kartalları kadraj dışında.
Üretim: `kod/kapak2_katman.py ASSET_DIR OUT [N1..N4]`, sonra `kod/kapak2_yazi.mjs OUT FONT_DIR(saira-condensed) HEDEF`.

**9:16 Cover: Kragen_9x16.jpg** (`kod/kapak4_dik.py` Szene, dann `kod/kapak_dik.mjs`). Text und Streifen liegen im mittleren 3:4 Ausschnitt.

**ALEVSİZ TUR (Boran alevli arka planı fazla buldu, tıklama oranı %3,7): Kragen_Ruhig_1_Lupe (önerilen), _2_Handbuch, _3_Ruinen_kalt.** Seçim bekleniyor. Üretim: `kod/kapak4_kalt.py` (asker katmanı `MANN=` ve soğuk yıkıntı), `kod/kapak5.mjs` (büyüteç ve el kitabı). Büyüteçteki yaka filmin 3D sahnesinden (288,8 s).

# Siyah Panzer üniforması: görsel promptları

## A. Gerçek fotoğraflar (`gorsel/`)

| Dosya | Boy | Ne işe yarar | Ne yapılacak | Öncelik |
|---|---|---|---|---|
| `08_Offizier_Portraet_1941.jpg` | 537x800 | ANA GÖRSEL: hook ve final | Büyüt + renklendir | 1 |
| `03_Panzer_IV_Besatzung.jpg` | 792x1200 | Siyah üniformalı mürettebat, yakın | Büyüt + renklendir | 1 |
| `05_Uebung_Rauch_schwarze_Uniform.jpg` | 1500x981 | Feldgrau ile siyah aynı karede | Büyüt + renklendir | 1 |
| `01_Belgorod_556_original_farbe.jpg` | 1600x1073 | ORİJİNAL renkli film | Yalnızca büyüt + solmayı düzelt | 1 |
| `02_Belgorod_Huegel_original_farbe.jpg` | 1600x1076 | ORİJİNAL renkli film | Yalnızca büyüt + solmayı düzelt | 1 |
| `04_Panzer_III_Landstrasse.jpg` | 1500x976 | Yazın, ceketsiz mürettebat | Büyüt + renklendir | 2 |
| `06_Sturmgeschuetz_Landstrasse.jpg` | 1200x794 | Hücum topu (kurukafa yasağı bölümü) | Büyüt + renklendir | 2 |
| `07_Tiger_Landstrasse.jpg` | 1500x984 | Geçiş planı | Büyüt + renklendir | 3 |
| `09_Neubaufahrzeug_Norwegen_1940.jpg` | 1200x845 | 1930'ların prototip tankı (Blatt 7) | Büyüt + renklendir | 2 |
| `10_Mackensen_Husarenuniform.jpg` | 2400 px | Siyah süvari üniforması (kurukafa) | Renklendir | 1 |
| `11_A7V_Elfriede_Paris.jpg` | 2290 px | İlk Alman tank tipi A7V | Aydınlat + renklendir | 2 |
| `12_Beutepanzer_1918.jpg` | 3200 px | 1918 Alman tankçıları | Renklendir | 1 |
| `13_Koenigstiger_1944.jpg` | 2690 px | Ardenler, kule üstünde mürettebat (karıştırılma) | Renklendir | 1 |
| `14_Uebung_Absprung.jpg` | 1500x981 | Siyahlı asker dumandan çıkıyor | Büyüt + renklendir | 2 |
| `15_Panzer_Staubwolke.jpg` | 1200x793 | Siyah silüetler uzaktan seçiliyor (kamuflaj) | Büyüt + renklendir | 2 |
| `16_Knoetel_Leibhusar_1899.jpg` | 1200x1600 | Flamada kurukafa olan süvari çizimi | DOKUNMA, ben canlandırırım | - |

**08 HAZIR:** yapay zekâ servisi bu fotoğrafı engelledi, yerelde büyütülüp renklendirildi: `gorsel/renkli/08_Offizier_Portraet_1941_renk.jpg` (2048x3192). Başka servise verme.

**Kurallar:** Yüz, duruş ve kadraj aynı kalır. Hiçbir şey eklenmez, silinmez, yeniden çizilmez. Semboller bulanıklaştırılmaz. Çıktı en az 3000 px. Adın sonuna `_renk` (renklendirilen) ya da `_hd` (yalnızca büyütülen) ekle.

### 01 ve 02: orijinal renkli, renklendirme YOK

```
Restore and upscale this original 1943 color slide. It is already in color: do not recolor it. Gently correct the faded cyan-green cast, open the shadows slightly, remove dust spots and scratches. Keep the composition, faces, poses and film grain exactly as they are. Do not add, remove or redraw anything. The uniforms stay black. Output at least 3000 px on the long side.
```
Senaryoda "sonradan renklendirilmedi" diyoruz. Bu yüzden renkler yeniden üretilmemeli.

### 08_Offizier_Portraet_1941

```
Colorize and upscale this black and white 1940s photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Do not add, remove or redraw anything. Do not beautify or change faces. Do not invent insignia or text. Colors: deep black wool jacket and black cap with slight natural sheen, thin dusty rose-pink piping around the whole collar, the collar patches and the cap chevron, silver-white eagles, silver metal skulls on the collar patches, dark grey shirt, black tie, matte silver shoulder boards, natural weathered skin, out-of-focus green foliage behind. Muted, natural 1940s color palette. No saturated or painted look. Output at least 3000 px on the long side.
```
Pembe soluk olsun, neon değil. Yandaki arşiv yazısını silme, ben kırparım. Yüz değişirse o sonucu kullanma.

### 03_Panzer_IV_Besatzung

```
Colorize and upscale this black and white 1940s photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Do not add, remove or redraw anything. Do not beautify or change faces. Do not invent insignia or text. Colors: faded black wool uniforms, natural sunburnt skin, one white head bandage, tank in dark sand yellow with olive green and red-brown camouflage patches, dusty pale road, warm summer light. Muted, natural 1940s color palette. No saturated or painted look. Output at least 3000 px on the long side.
```
Kumaş siyah kalsın, laciverte ya da kahverengiye kaçmasın.

### 05_Uebung_Rauch_schwarze_Uniform

```
Colorize and upscale this black and white 1940s photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Do not add, remove or redraw anything. Do not beautify or change faces. Do not invent insignia or text. Colors: the man in the foreground in a deep black uniform, the soldiers on the right in field-grey (grey-green) wool, tank in dark grey, grey-white and dark smoke, bare brown trees, early spring light. Muted, natural 1940s color palette. No saturated or painted look. Output at least 3000 px on the long side.
```
En önemli ayrım: ortadaki siyah, sağdakiler gri-yeşil.

### 04_Panzer_III_Landstrasse

```
Colorize and upscale this black and white 1940s photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Do not add, remove or redraw anything. Do not beautify or change faces. Do not invent insignia or text. Colors: two men bare-chested with natural tanned skin, dark uniform trousers and caps in faded black, one light work shirt, tank in dusty dark sand yellow, dry grass, pale summer sky. Muted, natural 1940s color palette. No saturated or painted look. Output at least 3000 px on the long side.
```

### 06_Sturmgeschuetz_Landstrasse

```
Colorize and upscale this black and white 1940s photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Do not add, remove or redraw anything. Do not beautify or change faces. Do not invent insignia or text. Colors: assault gun in dusty dark sand yellow, crew in field-grey, pale dirt road, dry summer grass, light blue sky. Muted, natural 1940s color palette. No saturated or painted look. Output at least 3000 px on the long side.
```
Buradaki mürettebat siyah değil, feldgrau.

### 07_Tiger_Landstrasse

```
Colorize and upscale this black and white 1940s photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Do not add, remove or redraw anything. Do not beautify or change faces. Do not invent insignia or text. Colors: tank in dark sand yellow with soft green and brown camouflage where tones suggest it, wet brown mud, leafless trees, cool grey-blue sky. Muted, natural 1940s color palette. No saturated or painted look. Output at least 3000 px on the long side.
```


### 09_Neubaufahrzeug_Norwegen_1940
```
Colorize and upscale this black and white photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Do not add, remove or redraw anything. Do not beautify or change faces. Do not invent insignia or text. Colors: tank in matte dark grey steel, pale dry road, light canvas on the ground, cold spring light, pale blue sky. Muted, natural period color palette. No saturated or painted look. Output at least 3000 px on the long side.
```

### 10_Mackensen_Husarenuniform
```
Colorize and upscale this black and white photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Do not add, remove or redraw anything. Do not beautify or change faces. Do not invent insignia or text. Colors: deep black hussar tunic with white and silver cords, black cap with white piping, white moustache, natural skin, warm grey studio background. Muted, natural period color palette. No saturated or painted look. Output at least 3000 px on the long side.
```
Şapkadaki işaret bulanık. Yapay zekâ oraya kurukafa çizerse o sonucu kullanma. Alttaki numara kalsın, ben kırparım.

### 11_A7V_Elfriede_Paris
```
Colorize and upscale this black and white photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Do not add, remove or redraw anything. Do not beautify or change faces. Do not invent insignia or text. Colors: camouflaged tank in ochre, green and red-brown patches, French soldiers in horizon blue, civilians in dark coats, wet grey cobblestones, overcast winter sky. First brighten the underexposed image gently. Muted, natural period color palette. No saturated or painted look. Output at least 3000 px on the long side.
```

### 12_Beutepanzer_1918
```
Colorize and upscale this black and white photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Do not add, remove or redraw anything. Do not beautify or change faces. Do not invent insignia or text. Colors: muddy grey-brown tank with black and white iron crosses, soldiers in field-grey wool with worn brown leather, green-brown grass, pale sky. Muted, natural period color palette. No saturated or painted look. Output at least 3000 px on the long side.
```

### 13_Koenigstiger_1944
```
Colorize and upscale this black and white photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Remove the small red ink marks and paper scratches. Do not add, remove or redraw anything else. Do not beautify or change faces. Do not invent insignia or text. Colors: tank in dark yellow, olive green and red-brown camouflage, American soldiers in olive drab, brown wet mud, patches of snow, cold grey sky. Muted, natural period color palette. No saturated or painted look. Output at least 3000 px on the long side.
```

### 14_Uebung_Absprung
```
Colorize and upscale this black and white photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Do not add, remove or redraw anything. Do not beautify or change faces. Do not invent insignia or text. Colors: the man on the tank in black uniform, the man on the left in field-grey, tank dark grey, white and grey smoke, bare brown trees, early spring light. Muted, natural period color palette. No saturated or painted look. Output at least 3000 px on the long side.
```

### 15_Panzer_Staubwolke
```
Colorize and upscale this black and white photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Do not add, remove or redraw anything. Do not beautify or change faces. Do not invent insignia or text. Colors: crew as black figures against a very pale sky, tank dark sand yellow, thick beige dust, dry green-brown shrubs, white cottages. Muted, natural period color palette. No saturated or painted look. Output at least 3000 px on the long side.
```

`belge/` klasöründeki emir sayfalarına dokunma. Onları yapay zekâdan geçirirsek harfler değişir. Zaten yüksek çözünürlüklüler.

## B. Üretilecek sahneler (yeniden canlandırma)

Gerçek filmi olmayan anlar için. Hepsi 16:9, en az 1920x1080, tercihen 4K. Yüz görünmez. Videoda köşede küçük "Rekonstruktion" yazısı olur. YouTube'a yüklerken "değiştirilmiş veya sentetik içerik" sorusuna evet denir.

**Her promptun sonuna ekle:**
```
Photorealistic cinematic film still, 35mm film, shallow depth of field, single motivated light source, deep shadows, muted desaturated colors, fine film grain, 16:9. No faces visible, no text, no logos, no swastikas, no modern objects.
```

### R1_Oel_Vergleich (Videonun ana görüntüsü, bölüm 2)
```
Extreme macro, two pieces of 1930s wool cloth lying side by side, left field-grey (grey-green), right deep black, the same drop of dark engine oil has just landed on each: on the grey cloth it spreads as a clearly visible dark stain, on the black cloth it is almost invisible, low raking side light showing the wool fibers.
```
Hareket (görselden videoya, 1080p, 5 saniye):
```
Slow push-in. The oil soaks slowly into both cloths. Nothing else moves.
```

### R2_Haende_Laufrolle (Bölüm 2)
```
Close-up of a mechanic's grease-covered hands working on the steel road wheel of a 1930s tank, black wool sleeves, dirt and grease on the metal, cold morning light from the side.
```
Hareket (görselden videoya, 1080p, 5 saniye):
```
Hands wipe slowly across the metal, slight handheld movement.
```

### R3_Innenraum (Bölüm 4)
```
Inside a cramped 1940 medium tank, view past the shoulder of a crewman in a short black jacket seen from behind, narrow space full of plain steel levers and edges, one thin beam of daylight falling through an open hatch, dust in the air.
```
Hareket (görselden videoya, 1080p, 5 saniye):
```
Dust drifts through the light beam, the man leans slightly forward, camera almost still.
```

### R4_Jacke_Knoepfe (Bölüm 4)
```
Close-up of a short black wool double-breasted jacket with wide lapels hanging on a plain wooden stand, no outer pockets, a hand folds the front flap back to show buttons hidden under the cloth, soft light from a window.
```
Hareket (görselden videoya, 1080p, 5 saniye):
```
Slow tilt down along the front of the jacket while the hand closes the flap.
```

### R5_Schreibtisch (Bölüm 3; kâğıda gerçek emri ben yerleştiririm)
```
A dark 1930s government office at night, a heavy wooden desk seen from slightly above, one completely blank sheet of old paper lying flat and centered under a brass desk lamp, ink stamp and fountain pen beside it.
```
Hareket (görselden videoya, 1080p, 5 saniye):
```
Very slow push-in towards the blank paper, the lamp flickers once softly.
```

### R6_Schutzmuetze_Kopfhoerer (Bölüm 4)
```
Still life on a scratched steel surface: a large padded black wool beret-like tank crew cap with a thick rounded crown, next to it 1930s military radio headphones with black leather band and cable, side light.
```
Hareket (görselden videoya, 1080p, 5 saniye):
```
Slow lateral slide from the cap to the headphones.
```

### R7_Totenkopf_Makro (Bölüm 6)
```
Extreme macro of a small silver metal skull with crossed bones pinned on a black wool collar patch edged with thin dusty rose-pink piping, tiny scratches in the metal, narrow light passing over it.
```
Hareket (görselden videoya, 1080p, 5 saniye):
```
A narrow light sweeps slowly over the metal, camera still.
```

### R8_Kleiderkammer (Bölüm 5)
```
A 1935 German military clothing depot, long wooden shelves with neatly folded field-grey uniforms, one single stack of black cloth among them, a storekeeper's hand resting on the black stack, dust and window light.
```
Hareket (görselden videoya, 1080p, 5 saniye):
```
Slow dolly along the shelves until the black stack is centered.
```

### R9_Schilfgruen_ueber_Schwarz (Bölüm 8)
```
Close-up of hands buttoning a reed-green cotton drill jacket over a black wool jacket, the black collar still visible at the neck, face out of frame, daylight at the edge of a birch forest.
```
Hareket (görselden videoya, 1080p, 5 saniye):
```
Hands close the last button, the black disappears under the green.
```

### R10_Strasse_Abend (Bölüm 7, karıştırılma anlatımı)
```
An empty country road in the hills of Bohemia in early May, evening light, young green on the trees, dust hanging in the air above the road as if a column has just passed, no people.
```
Hareket (görselden videoya, 1080p, 5 saniye):
```
Dust settles slowly, very slow push-in along the road.
```

### R11_Uniformteile_Draufsicht (Bölüm 3; parçalar anlatım sırasıyla 3D olarak belirir)
```
Top-down view of five separate clothing items laid out with wide gaps on a dark neutral surface: a padded black wool beret-like tank cap, a short black double-breasted wool jacket with wide lapels and no outer pockets, black wool trousers, a dark grey shirt with collar, a black tie. Even soft light, sharp detail, nothing touching anything else.
```
Hareket:
```
Yok: ben tek tek ayırıp 3D hareket veririm.
```

### R12_Motor_Oel (Bölüm 2)
```
Close-up of an open 1930s petrol tank engine, dark oil running slowly along a steel pipe and dripping, warm lamp light, black grease in every corner.
```
Hareket:
```
One drop swells and falls in slow motion, camera still.
```

### R13_Uniform_Buersten (Bölüm 2, 1940 kitabından cümle)
```
Close-up of hands brushing dried mud from a black wool jacket hanging on a wooden fence in a French village, summer 1940, evening light, dust flying off the cloth.
```
Hareket:
```
The brush moves twice, dust drifts into the light.
```

### R14_Schwarze_Baskenmuetze_1924 (Bölüm 2, İngilizler)
```
A simple black wool beret of the 1920s without any badge lying on a wooden table beside leather gloves and an oil can, grey daylight from a workshop window.
```
Hareket:
```
Slow push-in, dust in the light.
```

### R15_Bestellung_1935 (Bölüm 5, ret)
```
A 1935 German army office desk, a hand presses a wooden rubber stamp onto a blank form, next to it a small folded sample of black cloth and a sample of field-grey cloth, side light.
```
Hareket:
```
The stamp comes down, stays for a moment and lifts.
```

### R16_Werkstatt_Feldgrau (Bölüm 5, atölye)
```
Tank workshop at night, two mechanics in field-grey uniforms seen from behind working on a track, in front of them the silhouette of a man in black standing in the turret, one lamp, light smoke.
```
Hareket:
```
Smoke drifts, the mechanics work, slow push-in.
```

### R17_Zwei_Jacken (Bölüm 7)
```
Two almost identical short black double-breasted wool jackets without any insignia on two plain wooden stands side by side, dark studio, one narrow light from above.
```
Hareket:
```
The light moves slowly from the left jacket to the right one.
```

### R18_Turm_Silhouette (Bölüm 8)
```
Seen from far away across a wide steppe, a tiny man in black standing in the turret of a tank against a very bright sky, heat haze, dry grass in the foreground.
```
Hareket:
```
Heat shimmer and grass moving in the wind, very slow zoom in.
```

**Kontrol:** R4'te dışarıda cep görünürse, R7'de pembe neon olursa, R6'da başlık ince modern bereye benzerse o sonucu kullanma.

## C. Gerçek filmler

| Parça | Ne var | Bölüm |
|---|---|---|
| F1 | Sekiz tekerlekli zırhlı keşif aracı, köyden geçen tank | 8 (1941 emri tam bu mürettebat için) |
| F2 | Piyade taşıyan Panzer III | 5 |
| F3 | Kuleden bakış ve **gerçek tank içi, sürücü** | 4 |
| F4 | Açık kapaklı taret, yakın | 4 |
| F5 | Bozkırda tank birliği | 1 ile 2 arası, 8 |
| F6 | Yaklaşan tanklar | 7, 8 |
| F7 | Mola, kapak ve kupola yakın | 2 |

Kaynak: National Archives, 428-NPC-10661, hak durumu "Unrestricted". Orijinal tarama 720x480. Dosyaları 1080 yüksekliğe getirdim, ama bu gerçek Full HD değildir. Topaz gibi bir programın varsa `Panzerfilm_Auswahl.mp4` dosyasını oradan geçir: 1080p, "original detail" yüksek, keskinlik düşük, yüz düzeltme kapalı. Yoksa olduğu gibi kullanılır.
Ek: [Film Bulletin 48](https://archive.org/details/FB-48), Polonya 1939, 1280x720.

## D. Benim hazırlayacağım 3D ve grafikler (senden bir şey gerekmiyor)

- 08 portresi: derinlikli kamera, siyah beyaz zeminde parlayan kurukafa, kartal ve pembe kenar.
- R1: iki kumaş, damla yavaş çekimde; kamera kumaşın üzerinden geçer.
- R11: beş parça havada tek tek belirir, sonunda "60 Reichsmark".
- Emir sayfaları: masadan kalkar, 3D döner, fosforlu kalem cümleyi izler.
- Ceket üzerinde Heer ile Waffen-SS farkı: iki yaka ve kartalın yeri, resmi el kitabı levhalarından.
- 1921 rozeti: sade çizim. Yapay zekâya yaptırma, ayrıntıları uydurur.

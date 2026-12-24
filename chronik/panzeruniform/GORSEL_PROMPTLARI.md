# Siyah Panzer üniforması: görsel promptları

## A. Gerçek fotoğraflar (`gorsel/`)

| Dosya | Boy | Ne işe yarar | Ne yapılacak | Öncelik |
|---|---|---|---|---|
| `08_Offizier_Portraet_1941.jpg` | 537x800 | Finalde okunan portre | Büyüt + renklendir | 1 |
| `03_Panzer_IV_Besatzung.jpg` | 792x1200 | Siyah üniformalı mürettebat, yakın | Büyüt + renklendir | 1 |
| `05_Uebung_Rauch_schwarze_Uniform.jpg` | 1500x981 | Feldgrau ile siyah aynı karede | Büyüt + renklendir | 1 |
| `01_Belgorod_556_original_farbe.jpg` | 1600x1073 | ORİJİNAL renkli film | Yalnızca büyüt + solmayı düzelt | 1 |
| `02_Belgorod_Huegel_original_farbe.jpg` | 1600x1076 | ORİJİNAL renkli film | Yalnızca büyüt + solmayı düzelt | 1 |
| `04_Panzer_III_Landstrasse.jpg` | 1500x976 | Yazın, ceketsiz mürettebat | Büyüt + renklendir | 2 |
| `06_Sturmgeschuetz_Landstrasse.jpg` | 1200x794 | Hücum topu (kurukafa yasağı bölümü) | Büyüt + renklendir | 2 |
| `07_Tiger_Landstrasse.jpg` | 1500x984 | Geçiş planı | Büyüt + renklendir | 3 |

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


`belge/` klasöründeki emir sayfalarına dokunma. Onları yapay zekâdan geçirirsek harfler değişir. Zaten yüksek çözünürlüklüler.

## B. Üretilecek sahneler (yeniden canlandırma)

Gerçek filmi olmayan anlar için. Hepsi 16:9, en az 1920x1080, tercihen 4K. Yüz görünmez. Videoda köşede küçük "Rekonstruktion" yazısı olur. YouTube'a yüklerken "değiştirilmiş veya sentetik içerik" sorusuna evet denir.

**Her promptun sonuna ekle:**
```
Photorealistic cinematic film still, 35mm film, shallow depth of field, single motivated light source, deep shadows, muted desaturated colors, fine film grain, 16:9. No faces visible, no text, no logos, no swastikas, no modern objects.
```

### R1_Oel_Vergleich (Videonun ana görüntüsü, bölüm 3)
```
Extreme macro, two pieces of 1930s wool cloth lying side by side, left field-grey (grey-green), right deep black, the same drop of dark engine oil has just landed on each: on the grey cloth it spreads as a clearly visible dark stain, on the black cloth it is almost invisible, low raking side light showing the wool fibers.
```
Hareket (görselden videoya, 1080p, 5 saniye):
```
Slow push-in. The oil soaks slowly into both cloths. Nothing else moves.
```

### R2_Haende_Laufrolle (Bölüm 3)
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

### R5_Schreibtisch (Bölüm 2; kâğıda gerçek emri ben yerleştiririm)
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

### R10_Strasse_Abend (Açılış ve kapanış)
```
An empty country road in the hills of Bohemia in early May, evening light, young green on the trees, dust hanging in the air above the road as if a column has just passed, no people.
```
Hareket (görselden videoya, 1080p, 5 saniye):
```
Dust settles slowly, very slow push-in along the road.
```

**Kontrol:** R4'te dışarıda cep görünürse, R7'de pembe neon olursa, R6'da başlık ince modern bereye benzerse o sonucu kullanma.

## C. Gerçek filmler (dürüst durum)

| Film | Dosya boyu | Kullanım |
|---|---|---|
| [ADC-4360](https://archive.org/details/ADC-4360b), Neumark, Mayıs 1945 | 1280x720, görüntü yumuşak | Film oynar, yakın plan D bölümündeki HD kareden yapılır |
| [Film Bulletin 48](https://archive.org/details/FB-48), Polonya 1939 | 1280x720 | Tank kolları, kısa tam ekran planlar |

Siyah üniformanın yakından göründüğü, hakları açık, gerçek Full HD film bulamadım. YouTube kopyası 1080p Wochenschau dosyaları var, ama hakları belirsiz ve büyük olasılıkla sonradan büyütülmüş. Bu yüzden tam ekran planlar A'daki fotoğraflardan ve B'deki sahnelerden, 1080p olarak yapılır.

## D. Neumark karesi: filmden fotoğrafa geçiş

Dosya: `10_Neumark_Standbild_1945.png` (öncelik 1). Çıktı adı: `10_Neumark_Standbild_1945_hd.png`.

```
Restore and upscale this single frame from a 1945 black and white newsreel to a sharp 4K photograph. Keep it black and white. Keep the framing, perspective, proportions and the position of every person exactly identical, so the result can be laid precisely over the original film frame. Remove video noise and blur, recover natural cloth texture, field and road. The man in front wears a black wool tank crew jacket and trousers, a black peaked field cap, plain light-colored collar patches on both sides (no skulls), light shoulder boards, an eagle on his right chest with a badge below it, a belt and a white armband on his left arm. Keep all of these exactly where they are and do not make up additional insignia or text. Do not change, beautify or invent facial features: leave the face as soft as in the source. Natural film grain, no painted or plastic look.
```

Kadraj kayarsa geçiş tutmaz: çıktı girdiyle aynı en boy oranında olmalı, kırpılmamalı. İkinci bir renkli sürüm istersen bitmiş `_hd` dosyasını şununla renklendir:

```
Colorize this restored photograph. Change only the color, nothing else. Deep black wool uniform, white armband, olive drab American uniforms and helmets, brown-green spring field, pale dirt road, overcast sky. Muted, natural 1940s color palette.
```

**Geçiş:** Film oynar, kare bu anda donar, kamera adama yaklaşırken görüntü aynı kadrajdaki HD fotoğrafa erir. Ceket, kartal, kol bandı sırayla ince çizgiyle gösterilir. Sonra film kaldığı yerden devam eder.

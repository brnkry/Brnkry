# Narben: Görseller, filmler ve promptlar

## Sıra
1. Aşağıdaki linkten **orijinal** dosyayı indir (sana gönderdiklerimin bir kısmı küçük önizleme).
2. A bölümündeki promptla renklendir, adının sonuna `_renk` ekle.
3. B bölümündeki sahneleri üret.
4. Hepsini buraya yükle.

Yüzü değişen, yarası büyüyen ya da kaybolan sonucu kullanma. Yaralar olduğu gibi kalmalı.

## A. Fotoğraflar

| Dosya | Orijinal | Boyut | İşlem | Hak |
|---|---|---|---|---|
| 01 Nach der Mensur 1886, 02 Saal 1883, 03 Hirschgasse, 04 Vor dem Duell | [Heidelberg kitabı 1886](https://archive.org/details/heidelbergerstud00mays) | 2000 px ve üstü, gönderdiklerim yeterli | 01 ve 02 renk, 03 ve 04 olduğu gibi | Kamu malı |
| 05 Verbundene Studenten 1906 | [Commons](https://commons.wikimedia.org/wiki/File:Jewish_Students_After_Fencing_Exercise,_Heidelberg,_Germany_1906.JPG) | 640x440 | Renk ve büyütme, öncelikli | Fotoğrafçı bilinmiyor |
| 06 Bruns | [Commons](https://commons.wikimedia.org/wiki/File:Ludwig-bruns.png) | 569x738 | Renk ve büyütme | Kamu malı işaretli |
| 07 Albia Wien, en sağda Theodor Herzl | [Commons](https://commons.wikimedia.org/wiki/File:Herzl_(Albia).jpg) | 1453x1870 | Renk | Kamu malı işaretli |
| 08 Mensur 1925 | [Commons](https://commons.wikimedia.org/wiki/File:Mensur_Hirschgasse_1925.jpg) | 4341x3221 | Renk, EN ÖNCELİKLİ (3D salon sahnesi) | GFDL, kaynak yazılır |
| 09 Skorzeny 1943 | [Commons](https://commons.wikimedia.org/wiki/File:Lt._Col._Otto_Skorzeny,_September_1943.jpg) | 864x1152 | Renk, öncelikli (kapak adayı) | Kamu malı işaretli |
| 10 Skorzeny portre | [Commons](https://commons.wikimedia.org/wiki/File:Otto_Skorzeny_portait.jpg) | 2500x3499 | Renk, öncelikli (kapak adayı) | Kamu malı işaretli |
| 11 Skorzeny Kasım 1945 | [Commons](https://commons.wikimedia.org/wiki/File:Otto_Skorzeny.jpg) | 965x1200 | Renk | Kamu malı işaretli |
| 12 Röhm 1933 | [Commons](https://commons.wikimedia.org/wiki/File:Bundesarchiv_Bild_102-15282A,_Ernst_R%C3%B6hm.jpg) | 567x800 | Renk ve büyütme | Bundesarchiv, CC BY-SA 3.0, kaynak yazılır |
| 13 Röhm ve Hitler 1933 | [Commons](https://commons.wikimedia.org/wiki/File:Bundesarchiv_Bild_146-1982-159-21A,_N%C3%BCrnberg,_Reichsparteitag,_Hitler_und_R%C3%B6hm.jpg) | 857x1421 | Siyah beyaz kalsın | Bundesarchiv, CC BY-SA 3.0, kaynak yazılır |

17 Closs tablosu 1890: [Commons](https://commons.wikimedia.org/wiki/File:GA_Clo%C3%9F_-_Mensur_im_Walde_bei_T%C3%BCbingen_(1890).jpg), renkli, olduğu gibi kalır.

14 Schulenburg, 15 Debus ve 16 Dorpat zaten renkli, onlara dokunma.

**Her fotoğraf için prompt.** `COLORS` yerine tablodaki satırı koy:
```
Colorize and upscale this black and white photograph. Keep the composition, faces, poses, focus and film grain exactly as they are. Do not add, remove or redraw anything. Do not beautify or change faces. Keep every existing scar exactly as it is, same size, same place, do not enlarge, add or remove scars. Do not invent insignia or text. Colors: COLORS. Muted, natural period color palette. No saturated or painted look. Output at least 3000 px on the long side.
```

| Dosya | COLORS |
|---|---|
| 01 | `dark wood panelling, black and dark brown suits, white bandages and shirts, dull daylight from the windows` |
| 02 | `dark green garlands, dark suits, off-white padded fencing clothes, pale daylight through tall windows` |
| 05 | `natural skin tones, off-white bandages with dark dried stains, black suits, near black background` |
| 06 | `natural skin tone, dark brown hair and moustache, dark grey suit, neutral grey background` |
| 07 | `dark suits, student caps in muted blue, grey stone and wood background` |
| 18 (film karesi, giriş A) | `field-grey peaked cap with silver cord, natural skin, pale blue-grey sky, blurred green trees, dark brown wooden building` |
| 19 (portre, giriş B) | `medium brown hair, natural skin, field-grey uniform at the lower edge, dark blue-grey curtain` |
| 08 | `dark suits, white shirts, dark green garlands, muted flags, pale daylight` |
| 09 | `field-grey uniform, black collar patches, silver insignia, dark green railway carriage, natural skin tone` |
| 10 | `field-grey uniform, black collar patches, silver insignia, dark grey curtain, brown hair, natural skin tone` |
| 11 | `dark olive uniform without insignia, worn beige wall, brown wooden table and chair, white cloth` |
| 12 | `brown uniform and cap, dark leather belt, pale overcast sky, natural skin tone` |

## B. Üretilecek sahneler

16:9, en az 1920x1080, tercihen 4K, hareket 5 saniye. Videoda köşede küçük "Rekonstruktion" yazar. YouTube'da "değiştirilmiş veya sentetik içerik" sorusuna evet denir.

**Her görsel promptunun sonuna ekle:**
```
Photorealistic cinematic film still, 35mm film, shallow depth of field, single motivated light source, deep shadows, cold blue-grey desaturated colors, fine film grain, 16:9. No faces visible, no blood, no text, no logos, no flags, no modern objects.
```

### R1_Klinge
```
Extreme macro of a long, straight, narrow 1900s German student fencing blade lying on dark wood, the round steel hand guard out of focus behind it, one thin line of cold window light running along the edge.
```
Hareket: `The line of light travels slowly along the blade from the guard to the tip, camera still.`

### R2_Fuesse_Linie
```
Low angle at floor level in an old wooden hall, two pairs of black leather boots standing opposite each other about one meter apart on worn floorboards, a chalk line on the floor in front of each pair, dust in the backlight.
```
Hareket: `The boots do not move at all, dust drifts through the light, very slow push-in.`

### R3_Arzttisch
```
A small wooden table in a 1900s student fencing hall, white cotton bandages, a curved needle with thread on a metal tray, a brass basin with clear water, blurred men in dark suits far in the background.
```
Hareket: `The water in the basin ripples slightly, slow slide to the right.`

### R4_Rotwein
```
A single glass of red wine and a folded white cloth on a dark tavern table, an old student cap beside it, one narrow light from above, black background.
```
Hareket: `The wine moves gently in the glass, very slow push-in.`

### R5_Muetze_Band
```
Close-up of a small 1920s German student cap and a plain ribbon sash lying on an open leather-bound book, wooden desk, cold light from a window on the left.
```
Hareket: `Slow camera slide, dust in the light.`

### R6_Zwei_Muetzen
```
Two caps side by side on a dark wooden chest of drawers, left an old 1920s student cap, right a plain field-grey peaked officer's cap without any badges, soft side light, black background.
```
Hareket: `The light moves slowly from the left cap to the right cap.`

### R7_Leerer_Stuhl
```
An empty plain wooden chair standing alone in a large dark courtroom of the 1940s, rows of empty benches behind it, one shaft of cold daylight from a high window.
```
Hareket: `Very slow push-in towards the empty chair, dust in the light.`

### R8_Haus_geschlossen
```
A large German villa of the 1900s on a hillside at dusk in autumn 1935, all windows dark, shutters closed, an iron gate with a chain, wet leaves on the path, no people.
```
Hareket: `Leaves move in the wind, slow push-in towards the gate.`

### R9_Gesetzbuch
```
A thick old law book lying open on a judge's desk, pages out of focus and unreadable, a hand in a black robe sleeve closes the cover, brass lamp switched off, cold window light.
```
Hareket: `The hand closes the book slowly, dust rises.`

### R10_Zwei_Schatten (deneme: stil B'nin gerçek film hali)
```
Wide shot of a dark old wooden hall with tall arched windows, two men in black silhouette standing upright opposite each other at a fixed distance, right arms raised high above their heads holding long straight narrow fencing blades that cross in the air, left hands behind their backs, silent spectators as dark shapes along the walls, strong cold backlight, haze.
```
Hareket: `The two men stand completely still, the blades tremble slightly, haze drifts through the backlight, very slow push-in.`

R10 iyi çıkarsa benim çizdiğim gölgelerin yerine geçer. Kollar bükük ya da kılıçlar kıvrık çıkarsa kullanma.

## C. Gerçek filmler

| Parça | Ne var | Kaynak |
|---|---|---|
| F1, F2, F3 | Skorzeny yakın plan, yaralar net | [Wochenschau 683, 1943](https://archive.org/details/youtube-xJjjXkWOpbU), 8:26, 8:38, 8:46 |
| F4 | Skorzeny askerlerin önünde | aynı film, 8:29 |
| F5, F6 | Mussolini otelin önünde, Storch uçağının kalkışı | [Wochenschau 681, 1943](https://archive.org/details/1943-09-22-Die-Deutsche-Wochenschau-681), 20:36, 21:32 |
| F7, F8 | Heidelberg, 1930'lar ev filmi | [archive.org](https://archive.org/details/double-8-unknown-001) |
| Apollo 11 | Hazırlık ve kalkış | [NASA](https://images.nasa.gov/details/KSC-19690716-MH-NAS01-0001-Apollo_11_Launch_President_Johnson_Jack_King_Narration_Press_Site-B_1372) |
| Mahkeme | Volksgerichtshof salonu, 1944 | [archive.org](https://archive.org/details/verraeter-vor-dem-volksgerichtshof-1944) |

Wochenschau filmlerinin Almanya'daki hak durumu kesin değildir, önceki videolarda da aynı kaynağı kullandık. Film parçaları 480 ile 544 satır. Topaz varsa 1080p, yüz düzeltme kapalı, çünkü yüz düzeltme yarayı siler.
Gerçek bir Mensur filmi (o dönemden, hakları temiz) bulamadım. Bu yüzden düelloyu çizimle anlatıyoruz.

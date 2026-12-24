# Stahlhelm videosu: rakip analizi, plan ve kaynaklar

## 1. Rakip video ("Warum hatten deutsche Stahlhelme diesen Nackenschutz?", 13:03)

- **Yapı:** tarladan çıkan paslı miğfer, Pickelhaube, siper, Bier ve Schwerd, Verdun, şeklin açıklaması, dezavantajlar, 2. Dünya Savaşı modelleri, savaş sonrası, özet, yine tarladaki miğfer.
- **Güçlü yanı:** konu iyi, kanca anlaşılır, tek bir soruya sadık kalıyor.
- **Zayıf yanı:** 87 kesme; çoğunlukla düz 2D çizim, yavaş zoomlu arşiv fotoğrafı, sarı yazı kartları, stok görüntü, tekrar eden kareler. Şeklin neyi değiştirdiği söyleniyor ama gösterilmiyor. Uzun özet bölümü tempoyu düşürüyor.

### Orada desteksiz ya da fazla basit olan noktalar

| İddia | Durum |
|---|---|
| "Ense koruması yalnızca Almanlarda vardı" | Fazla kesin. 15. yüzyıl Schaller'inde de vardı, Fransız ve Amerikan deneme miğferlerinde de (Dean). Doğrusu: 1916'da seri üretilenler içinde en derin inen Alman miğferiydi |
| Şekil yağmuru enseden uzak tutmak için de seçildi | Tasarım nedeni olarak kaynak bulamadım, kullanmıyoruz |
| Miğferden sonra yaralanmalarda kesin yüzde | Kaynaklar yalnızca "belirgin düştü" diyor, yüzde vermiyoruz |
| Schwerd/Bier yaraların yerini tek tek saydı | Schwerd'in baş yaralarını incelediği İngilizce Vikipedi'de geçiyor, ayrıntısı doğrulanmadı, kullanmıyoruz |
| Schaller'den kopyalandı | Doğrudan örnek alındığına müze düzeyinde kaynak yok. Yalnızca "benzer çözüm daha önce de vardı" diyoruz |

## 2. Bizim fikrimiz

- **Farklı hikâye:** Video tarladaki miğferle değil, 1918'de reddedilen Amerikan miğferiyle açılır. Aynı şekil 1983'te Amerika'da, 1992'de Bundeswehr'de geri gelir. Rakipte bu halka yok.
- **Ana görsel fikir: ışık = şarapnel, gölge = koruma.** Üç aynı baş, üç miğfer, tek gezen ışık. Seyirci farkı anlatılmadan görür.
- **Stil:** Gerçek ışın izlemeli 3D (Blender Cycles), buz mavisi ve koyu gri, tek sıcak renk patlama ve kıvılcım. Ekranda çok az yazı, sarı yazı yok.
- **Gerçek malzeme:** Dean'in 1920 kitabındaki çizim ve levhalar (LOC: bilinen telif kısıtlaması yok), arşiv fotoğrafları.
- **Görüntü üretimi:** Kısa kahraman planlar tam 3D hareketle; diğer planlar yüksek kaliteli tek kareden derinlik haritasıyla kamera hareketi (hızlı); belge ve fotoğraflar mevcut motorumuzla.
- **Modellerin sınırı:** Miğferler yayımlanmış ölçülere göre (Dean s. 134, Vikipedi 66 numara) elle modellendi, tarama değildir. Işık sahnesi bir görselleştirmedir, balistik deney değildir. Film yapımında kenar hattı müze fotoğraflarıyla bir kez daha karşılaştırılacak.

## 3. Gerçek tablosu

Dean = Bashford Dean, *Helmets and Body Armor in Modern Warfare*, 1920 ([archive.org](https://archive.org/details/helmetsbodyarmor00dean)).

| Senaryo | Bilgi | Kaynak |
|---|---|---|
| 1 | Model No. 5 reddedildi: İngiliz miğferine yeterince uzak değil, Almanınkine fazla yakın | Dean s. 216; [Met](https://www.metmuseum.org/perspectives/bashford-dean-and-helmet-design-during-world-war-i), [Met nesne kaydı](https://metmuseum.org/toah/works-of-art/2013.582) |
| 1 | "It would unquestionably have saved the lives of many of our soldiers" | Dean s. 217 |
| 1 | Dean Met'in silah ve zırh küratörü | [Met](https://www.metmuseum.org/perspectives/life-of-bashford-dean) |
| 2 | Pickelhaube ve kepi şarapneli durdurmazdı | [de.wikipedia](https://de.wikipedia.org/wiki/Stahlhelm), [PLOS ONE](https://pmc.ncbi.nlm.nih.gov/articles/PMC7018002) |
| 2 | Yaralar: mermi parçası/şarapnel %50,66, tüfek/makineli %34,05 (Service de Santé, 30.06.1918) | Dean s. 69 dipnot |
| 2 | Yaraların en az %60'ı orta ve düşük hızlı parçalardan | Dean s. 70 |
| 3 | Yemek kabı anekdotu, çelik takke | Dean s. 65 (anekdot olarak veriyoruz) |
| 3 | "Hastaneye değil mezarlığa" | Dean s. 66 |
| 3 | Adrian Temmuz 1915, Brodie 1915 | de.wikipedia |
| 4 | 15.08.1915 mektubu, Falkenhayn, 04.09 Berlin, 20.11 Kummersdorf, aralık cephe denemesi, ocak sonu 30.000 adet, Verdun | de.wikipedia (kaynağı: Baer, *Vom Stahlhelm zum Gefechtshelm*, Bd. 1) |
| 4 | Schwerd: Hannover'de takım tezgâhları kürsüsü | [de.wikipedia, NDB](https://de.wikipedia.org/wiki/Friedrich_Schwerd) |
| 5 | Ense, şakak ve kulakta İngilizden 2 inçten (5 cm) fazla derin; "we may fairly assume" | Dean s. 134 |
| 5 | Dean'in Model 2'si antik Yunan ve 15. yüzyıl İtalyan miğferlerinden | Dean s. 212 |
| 6 | Ağırlık: Alman 2 lb 10,5 oz, İngiliz 2 lb 2,5 oz (fark yaklaşık 225 g) | Dean s. 134 |
| 6 | Kulak oyuklu M1918, gürültü ve işitme | de.wikipedia |
| 6 | Tabanca mermisine dayanım; alın plakası 5-7 pound, seyrek kullanıldı | Dean s. 138-139 |
| 6 | Basınç dalgası deneyi, tepede en iyi Adrian, ibik varsayımı, balistikte Adrian daha zayıf | PLOS ONE 13.02.2020 |
| 7 | Propagandada siluet; "Der Stahlhelm" birliği 1918-1935 | [en.wikipedia](https://en.wikipedia.org/wiki/Stahlhelm), de.wikipedia |
| 7 | M1935, 25.06.1935, Schwerd yine katıldı | en.wikipedia |
| 7 | Bundeswehr 1956 ABD tipi; BGS ve polis eski şekil; Wehrmacht görünümünden uzaklaşma isteği | de.wikipedia, en.wikipedia, [Deutsches Panzermuseum](https://daspanzermuseum.de/en/objekt-of-the-month-05-2024/) |
| 8 | Kevlar miğfer: 1970'lerde Natick, beyzbol kaskı karşılaştırması, "Fritz", Grenada 1983 | [American Heritage](https://www.americanheritage.com/new-army-helmet), [en.wikipedia](https://en.wikipedia.org/wiki/Personnel_Armor_System_for_Ground_Troops) |
| 8 | Bundeswehr Gefechtshelm 1992, aramid | de.wikipedia |
| 8 | "a problem about which the General Staff gives no data" | Dean s. 309 dipnot |

### İkinci kaynakla doğrulananlar (senaryo v2)

| Bilgi | Kaynak |
|---|---|
| İlk 30.000 miğfer 30.01.1916'da Thale'den Verdun önündeki birliklere; toplam yaklaşık 7,5 milyon | [Hüttenmuseum Thale](https://st.museum-digital.de/index.php?t=objekt&oges=42768) |
| Schwerd topçu yüzbaşısı; 20.11.1915 deneme; 23.11.1915 Savaş Bakanlığı tavsiyesi | [vestes-bellica](https://www.vestes-bellica.com/de/schwerpunkte/erster-weltkrieg/das-deutsche-reichsheer-im-weltkrieg-uniformierung-und-ausruestung-kopfbedeckungen-stahlhelm-i) |
| 1935 yazı, daha küçük ve hafif, Schwerd'in miğferinden türetildi, yaklaşık 25 milyon, mutfak süzgeci | [DHM/LeMO](https://www.dhm.de/lemo/kapitel/zweiter-weltkrieg/kriegsverlauf/stahlhelm-1935) |
| 1918 kulak oyuklu model, daha iyi işitme için | [Australian War Memorial](https://awm.gov.au/collection/C286315) |
| Delik halkası, basılmış delik, ham kenar | [Warfare History Network](https://warfarehistorynetwork.com/article/collecting-german-helmets-of-world-war-ii/), DHM (1940 ve 1942 değişiklikleri) |
| Sağda ülke renkleri, solda kanatları kapalı kartal, renklerin kalkması | Handbook on German Army Identification, 1943 ([archive.org](https://archive.org/details/handbookongerman02unit)) |
| Doğu Madalyası 26.05.1942'de ihdas edildi | [DHM/LeMO](https://www.dhm.de/lemo/bestand/objekt/20061560) |
| Bundeswehr'in Wehrmacht görünümünden ayrılma isteği, Amerikan tipi miğfer | [Deutsches Panzermuseum](https://daspanzermuseum.de/en/objekt-of-the-month-05-2024/) |

DHM metni kartalı sağa, kalkanı sola yazıyor. 1943 el kitabı ve elimizdeki fotoğraflar tersini gösteriyor, senaryo bunlara uyuyor.

**Tek kaynakta kalan:** Bundeswehr'in 1992 yılı (Vikipedi). **Bizim okumamız:** 01'deki "Schmid" ismi ve madalya kurdelesi fotoğraftan okundu; isim bu yüzden "vermutlich" ile veriliyor.

**Metinden çıkarılanlar:** M1935'te Schwerd'in katkısı ve 15.08.1915 mektubu (yalnızca Vikipedi), basınç dalgası deneyi (tempo).

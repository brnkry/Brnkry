# Foto filmi araçları (Otto Carius, 9:16)

Sıra: `gross.py` (büyütme) → `ab.py` (renk) → `bau.py` (nesne kesimi, arka plan doldurma, derinlik; ayarlar `plan.py`) → `../kino/f1.py ... f4.py` (sahneler ve geçişler).
Fotoğraflar, modeller ve çıktılar repoda yok (üçüncü taraf hakları). `lauf.sh` / `lauf2.sh` kuyruk çalıştırıcısı, `probe.py` ön izleme karesi.

Hızlı yol: `kette.sh kette.txt` (`gross2.py` + `ab.py`, bitince kuyruğa yazar), `lauf.sh` + `lauf2.sh` (kuyruktan `bau.py`), `sicher.sh` (biten dosyaları diske kopyalar), `voll2.sh BAŞ SON İŞLEM` (film parçaları), `misch.sh` (birleştirme + ses). Aynı anda en çok 2 `bau.py` (her biri 4 GB'a kadar).

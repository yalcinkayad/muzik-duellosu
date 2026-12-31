# muzik-duellosu

İki kişilik müzik tanıma oyunu. `index.html` tek başına çalışır; internet bağlantısı ister.

- `simge/` ve `manifest.webmanifest`: ana ekran simgesi ve uygulama adı
- `kaynak/sablon.html`: oyunun kendisi (şarkı listesi olmadan)
- `kaynak/data/`: sanatçı listeleri ve öne çıkarılan şarkılar
- `kaynak/topla.py`: şarkı bilgilerini iTunes Search API'den yavaş tempoda toplar (`kaynak/ham/` klasörü gerekir)
- `kaynak/tara.py`: kesitlerde şarkı adının söylendiği anları bulur (GitHub Actions'ta çalıştırıldı), `kaynak/basla.py` buna göre başlangıç saniyelerini seçer
- `kaynak/olustur.py`: listeyi temizler ve oyunu üretir

Şarkı kesitleri Apple'dan yayınlanır, bu depoda ses dosyası yoktur.

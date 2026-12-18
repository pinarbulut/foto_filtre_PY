# Mini Foto Filtre - Kod Açıklaması

## 1. Part: Çekirdek (src/core/islemler.py)

Bu dosyada sadece görüntü işlemleri var. Pencere ve butonla hiçbir işi yok. Her fonksiyon bir numpy dizisi alıyor ve yeni bir numpy dizisi döndürüyor.

### Temel fikir

Bir fotoğraf aslında sayılardan oluşan bir ızgara. Her pikselin üç değeri var: kırmızı (R), yeşil (G) ve mavi (B). Her biri 0 ile 255 arasında. Fotoğrafı numpy dizisine çevirince şekli `(yükseklik, genişlik, 3)` oluyor. Filtre uygulamak da bu sayılarla hesap yapmak demek.

### import satırları

```python
import numpy as np
from PIL import Image
```

- `numpy` pikselleri hızlıca işlemek için. Tüm fotoğrafa tek satırda işlem yapabiliyoruz.
- `PIL` (Pillow) fotoğrafı dosyadan açmak ve kaydetmek için.

### yukle(yol)

```python
def yukle(yol):
    return np.array(Image.open(yol).convert("RGB"))
```

- `Image.open(yol)` fotoğraf dosyasını açıyor.
- `.convert("RGB")` her pikselin 3 kanallı olmasını sağlıyor. Bazı dosyalar farklı formatta gelebiliyor.
- `np.array(...)` fotoğrafı sayı ızgarasına çeviriyor.

### kaydet(d, yol)

```python
def kaydet(d, yol):
    Image.fromarray(d.astype(np.uint8)).save(yol)
```

- `Image.fromarray(...)` sayıları tekrar fotoğrafa çeviriyor.
- `.astype(np.uint8)` değerlerin 0-255 arası tam sayı olmasını garantiliyor.
- `.save(yol)` dosyaya yazıyor.

### gri(d)

```python
def gri(d):
    g = 0.299 * d[:, :, 0] + 0.587 * d[:, :, 1] + 0.114 * d[:, :, 2]
    g = g.astype(np.uint8)
    return np.stack([g, g, g], axis=2)
```

- `d[:, :, 0]` tüm piksellerin kırmızı kanalı. `1` yeşil, `2` mavi.
- Düz ortalama yerine ağırlıklı ortalama alıyoruz. Göz yeşili en çok, maviyi en az görüyor.
- Sonuç tek kanal oluyor. `np.stack([g, g, g], axis=2)` bunu üç kanala kopyalıyor. Ekran RGB beklediği için gri de aslında R=G=B olan bir RGB.

### parlaklik(d, miktar)

```python
def parlaklik(d, miktar):
    sonuc = d.astype(np.int16) + miktar
    return np.clip(sonuc, 0, 255).astype(np.uint8)
```

- Her piksele `miktar` kadar ekliyoruz. Pozitifse aydınlanıyor, negatifse kararıyor.
- Tuzak: `uint8` en fazla 255 tutabiliyor. 220 + 60 = 280 olunca taşıp 24'e dönüyor ve beyaz yerine kara leke çıkıyor.
- Bu yüzden önce `int16` tipine çeviriyoruz. Bu tipte 280 sorunsuz duruyor.
- `np.clip(sonuc, 0, 255)` 255'ten büyükleri 255, 0'dan küçükleri 0 yapıyor. Sonra tekrar `uint8` yapıyoruz.

### negatif(d)

```python
def negatif(d):
    return (255 - d).astype(np.uint8)
```

- Her değeri 255'ten çıkarıyoruz. Siyah beyaz oluyor, renkler tersine dönüyor.
- Örnek: güneşin sarısı (255, 214, 60) negatifte (0, 41, 195) yani mora yakın maviye dönüyor.

### Nasıl test ettim?

Pencere henüz olmadığı için Python'da şöyle denedim:

```python
from src.core.islemler import *
d = yukle("ornek/manzara.png")
kaydet(gri(d), "gri.png")
```

Sonra `gri.png` dosyasını açıp sonuca baktım.

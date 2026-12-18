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

## 2. Part: Yeni filtreler (src/core/islemler.py)

Bu partta beş filtre ekledim. Bunların ikisini (eşik, sepya) numpy ile kendim yazdım. Kalan üçü (bulanık, kenar, keskinleştir) Pillow'un hazır filtreleri.

### import satırı değişti

```python
from PIL import Image, ImageFilter
```

- `ImageFilter` Pillow'un hazır filtrelerinin bulunduğu kısım. Bulanık, kenar ve keskinleştir için lazım.

### esik(d, t=128)

```python
def esik(d, t=128):
    g = gri(d)[:, :, 0]
    bw = np.where(g >= t, 255, 0).astype(np.uint8)
    return np.stack([bw, bw, bw], axis=2)
```

- Önce fotoğrafı gri yapıyoruz. `[:, :, 0]` ile tek kanalını alıyoruz. Gride üç kanal da aynı olduğu için hangisini aldığımız fark etmiyor.
- `np.where(g >= t, 255, 0)` her piksele bakıyor. Değer eşikten (128) büyük ya da eşitse 255 (beyaz), değilse 0 (siyah) yapıyor.
- Sonuçta ara ton kalmıyor, fotoğraf saf siyah beyaz oluyor.
- `t=128` varsayılan değer. Fonksiyonu çağırırken başka bir sayı da verebiliriz.
- Belge tarama ve QR okuma gibi işler bu yöntemle başlıyor.

### sepya(d)

```python
def sepya(d):
    r, g, b = d[:, :, 0], d[:, :, 1], d[:, :, 2]
    yr = 0.393 * r + 0.769 * g + 0.189 * b
    yg = 0.349 * r + 0.686 * g + 0.168 * b
    yb = 0.272 * r + 0.534 * g + 0.131 * b
    out = np.stack([yr, yg, yb], axis=2)
    return np.clip(out, 0, 255).astype(np.uint8)
```

- İlk satırda üç kanalı ayrı ayrı değişkenlere alıyoruz.
- Her yeni kanal eski üç kanalın ağırlıklı toplamı. Bu katsayılar fotoğrafa eski fotoğraf gibi sıcak, kahverengimsi bir ton veriyor.
- Toplamlar 255'i geçebiliyor. Örneğin beyaz bir pikselde `yr` yaklaşık 345 çıkıyor. Bu yüzden sonunda `np.clip` ile 0-255 arasına sıkıştırıyoruz.
- `np.stack(..., axis=2)` üç kanalı tekrar birleştirip RGB fotoğraf yapıyor.

### bulanik(d, yaricap=3)

```python
def bulanik(d, yaricap=3):
    im = Image.fromarray(d).filter(ImageFilter.GaussianBlur(yaricap))
    return np.array(im)
```

- Bulanıklaştırmada her piksel komşularının ortalamasına yaklaşıyor. Bu matematiği Pillow yapıyor.
- `Image.fromarray(d)` numpy dizisini Pillow resmine çeviriyor. `.filter(...)` ile filtreyi uyguluyoruz. `np.array(im)` ile tekrar numpy dizisine dönüyoruz.
- `yaricap` büyüdükçe fotoğraf daha çok bulanıklaşıyor.

### kenar(d)

```python
def kenar(d):
    im = Image.fromarray(d).convert("L").filter(ImageFilter.FIND_EDGES)
    k = np.array(im).astype(np.uint8)
    return np.stack([k, k, k], axis=2)
```

- Kenar bulma yan yana piksellerin arasında ani değişim olan yerleri işaretliyor. Örneğin gökyüzünün bitip dağın başladığı çizgi.
- `.convert("L")` fotoğrafı tek kanallı griye çeviriyor. Kenar bulmak için renk gerekmiyor.
- `FIND_EDGES` Pillow'un hazır kenar filtresi.
- Sonuç tek kanallı olduğu için gri fonksiyonundaki gibi `np.stack` ile üç kanala kopyalıyoruz.

### keskinlestir(d)

```python
def keskinlestir(d):
    im = Image.fromarray(d).filter(ImageFilter.SHARPEN)
    return np.array(im)
```

- Bulanığın tersi. Bulanık komşu pikseller arasındaki farkı azaltıyordu. Keskinleştirme bu farkı artırıyor ve kenarlar daha net görünüyor.
- Düz renkli bölgelerde pek etkisi olmuyor. Asıl kenarlarda belli oluyor.
- Bulanık ile aynı kalıp: numpy → Pillow → filtre → numpy.

### Bu partta ne öğrendim?

- Bazı filtreleri piksel piksel kendim yazabiliyorum (eşik, sepya).
- Zor matematiği olanlar için hazır kütüphane kullanmak daha mantıklı (bulanık, kenar, keskinleştir).
- numpy ile Pillow arasında `Image.fromarray` ve `np.array` ile gidip gelebiliyorum.

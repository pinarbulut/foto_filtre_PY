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

## 3. Part: Döndür, aynala ve damga (src/core/islemler.py)

Bu partla birlikte çekirdek bitti. Döndür ve aynala renk filtrelerinden farklı. Piksellerin değerini değil yerini değiştiriyorlar. Damga ise fotoğrafın üstüne yarı saydam yazı basıyor.

### import satırı değişti

```python
from PIL import Image, ImageDraw, ImageFilter, ImageFont
```

- `ImageDraw` resmin üstüne dikdörtgen ve yazı çizmek için.
- `ImageFont` yazının yazı tipini ve boyutunu seçmek için.

### dondur(d)

```python
def dondur(d):
    return np.rot90(d, k=-1).copy()
```

- `np.rot90` diziyi 90 derece çeviriyor. Normalde sola çeviriyor. `k=-1` verince sağa yani saat yönüne çeviriyor.
- Tek bir pikselin bile değeri değişmiyor. Sadece satırlar sütun oluyor.
- Boyut da yer değiştiriyor: 320×240 olan fotoğraf 240×320 oluyor.
- 4 kere döndürünce fotoğraf orijinal hâline geri dönüyor.
- `.copy()` dizinin bellekte düzgün sıralı (bitişik) olmasını sağlıyor. Yoksa Pillow fotoğrafı göstermekte sorun çıkarabiliyor.

### aynala(d)

```python
def aynala(d):
    return np.fliplr(d).copy()
```

- `np.fliplr` (flip left-right) her satırı ters çeviriyor. İlk sütun son sütun oluyor, ayna gibi.
- Bu da döndür gibi geometrik bir işlem. Değerler aynı kalıyor, sadece yerleri değişiyor.
- 2 kere aynalayınca fotoğraf eski hâline dönüyor.
- `np.flipud` ile dikey (üst-alt) aynalama da yapılabiliyor.

### damga(d, metin="© Foto Filtre")

Bu fonksiyon diğerlerinden uzun. Parça parça açıklıyorum.

**1) Fotoğrafı saydamlık kanalı olan formata çevir**

```python
    im = Image.fromarray(d.astype(np.uint8)).convert("RGBA")
    h, w = d.shape[0], d.shape[1]
```

- RGBA formatında RGB'ye ek olarak dördüncü bir kanal var: A (alpha). Bu kanal saydamlığı tutuyor. 0 tamamen şeffaf, 255 tamamen opak.
- `h` yükseklik, `w` genişlik.

**2) Yazı boyutunu ve yazı tipini seç**

```python
    punto = max(14, w // 16)
    try:
        font = ImageFont.truetype("arialbd.ttf", punto)
    except OSError:
        font = ImageFont.load_default()
```

- Yazı boyutu fotoğrafın genişliğine göre ayarlanıyor. Genişliğin 16'da biri, ama en az 14.
- Önce Arial Bold yazı tipini açmaya çalışıyoruz. Bilgisayarda yoksa hata vermesin diye Pillow'un varsayılan yazı tipini kullanıyoruz. `try / except` bu işe yarıyor.
- Not: Windows'ta Arial var, Türkçe karakterler düzgün çıkıyor. Varsayılan yazı tipi ise "ı" gibi harfleri gösteremeyebiliyor.

**3) Ayrı ve şeffaf bir katman oluştur**

```python
    katman = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ciz = ImageDraw.Draw(katman)
```

- Fotoğrafla aynı boyutta tamamen şeffaf bir katman açıyoruz. `(0, 0, 0, 0)` içindeki son 0 tamamen saydam demek.
- Yazıyı direkt fotoğrafa değil bu katmana çiziyoruz. `ciz` ile bu katmanın üstüne çizim yapabiliyoruz.

**4) Yazının boyutunu ölç ve yerini hesapla**

```python
    sol, ust, sag, alt = ciz.textbbox((0, 0), metin, font=font)
    tw, th = sag - sol, alt - ust
    pay = punto // 3
    x, y = w - tw - 2 * pay - 6, h - th - 2 * pay - 6
```

- `textbbox` yazının kaplayacağı kutunun köşelerini veriyor. Buradan yazının genişliğini (`tw`) ve yüksekliğini (`th`) buluyoruz.
- `pay` yazının etrafında bırakılan boşluk.
- `x, y` yazının başlayacağı nokta. Sağ alt köşeye denk gelecek şekilde hesaplanıyor.

**5) Yarı saydam şeridi ve yazıyı çiz**

```python
    ciz.rectangle([x - pay, y - pay, x + tw + pay, y + th + pay],
                  fill=(0, 0, 0, 110))
    ciz.text((x - sol, y - ust), metin, fill=(255, 255, 255, 235), font=font)
```

- Önce yazının arkasına koyu bir dikdörtgen çiziyoruz. `(0, 0, 0, 110)` siyah ama yaklaşık %43 opak. Arkasındaki fotoğraf hafif görünmeye devam ediyor.
- Sonra üstüne beyaz yazıyı yazıyoruz. `235` neredeyse opak demek.

**6) İki katmanı birleştir**

```python
    return np.array(Image.alpha_composite(im, katman).convert("RGB"))
```

- `alpha_composite` şeffaf katmanı fotoğrafın üstüne bindiriyor. Saydamlık değerlerine göre iki katmanı harmanlıyor.
- `.convert("RGB")` ile alpha kanalını atıp normal fotoğrafa dönüyoruz. Sonra numpy dizisine çeviriyoruz.

### Bu partta ne öğrendim?

- Döndür ve aynala değerleri değil piksellerin yerini değiştiriyor (geometrik işlem).
- Renk filtreleri ise değerleri değiştiriyor.
- Saydamlık alpha kanalında tutuluyor. Ayrı bir katmana çizip `alpha_composite` ile birleştirince yarı saydam damga elde ediliyor.

## 4. Part: Pencere (src/gui/uygulama.py) ve main.py

Çekirdek hazır olduğu için artık filtreleri butonlarla kullanacağımız bir pencere yaptım. Pencere için Tkinter kullandım. Tkinter Python ile birlikte geliyor, ayrıca kurmaya gerek yok.

### CLI ile GUI farkı: olay döngüsü

Komut satırı programı yukarıdan aşağı çalışıp bitiyor. Pencereli programda ise `mainloop()` programı bekletiyor. Pencere açık kalıyor ve kullanıcının tıklamalarını dinliyor. Bir butona basılınca Tkinter o butona bağlı fonksiyonu çağırıyor. Biz sadece "şu olunca şunu yap" kısmını yazıyoruz.

### import satırları

```python
import tkinter as tk

from PIL import Image, ImageTk

from src.core import islemler as F
```

- `tkinter` pencere, buton ve yazı kutusu için.
- `ImageTk` Pillow resmini Tkinter'ın gösterebileceği formata çeviriyor.
- `islemler as F` çekirdekteki fonksiyonları `F.gri`, `F.sepya` diye çağırmak için. Arayüz filtrelerin nasıl çalıştığını bilmiyor, sadece çağırıyor.

### Uygulama sınıfı ve `__init__`

Pencerenin tüm parçalarını ve ekrandaki fotoğrafı bir sınıfın içinde tutuyoruz. `self.` ile başlayan her şey sınıfın içindeki fonksiyonlardan erişilebiliyor.

```python
        self.kok = kok
        kok.title("Mini Foto Filtre")

        self.dizi = F.yukle("ornek/manzara.png")
```

- `kok` ana pencere. Başlığını "Mini Foto Filtre" yapıyoruz.
- `self.dizi` ekranda gösterilen fotoğrafın numpy dizisi. Açılışta örnek fotoğrafı yüklüyoruz.

### Buton çubukları

```python
        self._buton_cubugu([
            ("↻ Döndür", lambda: self.uygula(F.dondur)),
            ("⇄ Aynala", lambda: self.uygula(F.aynala)),
        ])
```

- Her satırda bir buton var: önce butonun üstündeki yazı, sonra tıklanınca çalışacak fonksiyon.
- `lambda` küçük, isimsiz bir fonksiyon. Butona "tıklanınca `self.uygula(F.dondur)` çalıştır" demek için kullanıyoruz. `lambda` olmadan yazsaydık fonksiyon buton oluşurken hemen çalışırdı.
- Parlaklık ve eşik gibi ek sayı isteyen filtrelerde iç içe lambda var: `lambda d: F.parlaklik(d, 40)`. Bu, "fotoğrafa 40 parlaklık ekle" demek.
- Yeni bir filtre eklemek için listeye bir satır eklemek yeterli.

### Resim alanı

```python
        self.resim_etiketi = tk.Label(kok)
        self.resim_etiketi.pack()
```

- `Label` normalde yazı göstermek için kullanılıyor ama resim de gösterebiliyor. Fotoğrafı burada gösteriyoruz.
- `.pack()` parçayı pencereye yerleştiriyor. Parçalar eklendiği sırayla yukarıdan aşağı diziliyor.

### Damga satırı

```python
        cerceve = tk.Frame(kok)
        cerceve.pack()
        self.damga_metni = tk.Entry(cerceve, width=24)
        self.damga_metni.insert(0, "© Adınız")
        self.damga_metni.pack(side="left")
        tk.Button(cerceve, text="Damgala", command=self.damgala).pack(side="left")
```

- `Frame` parçaları yan yana koymak için kullandığımız boş bir kutu.
- `Entry` kullanıcının yazı yazabildiği kutu. İçine başta "© Adınız" yazıyoruz.
- `side="left"` parçaları alt alta değil yan yana diziyor.
- `command=self.damgala` butona basılınca `damgala` fonksiyonunu çağırıyor.

En sonda `self.goster()` ile açılıştaki fotoğrafı ekrana basıyoruz.

### _buton_cubugu(butonlar)

```python
    def _buton_cubugu(self, butonlar):
        cerceve = tk.Frame(self.kok)
        cerceve.pack()
        for yazi, komut in butonlar:
            tk.Button(cerceve, text=yazi, command=komut).pack(side="left")
```

- Aynı kodu her buton için tekrar yazmamak için bu yardımcı fonksiyonu yaptık.
- Bir çerçeve açıyor. Listedeki her (yazı, komut) çifti için bir buton oluşturup yan yana diziyor.

### goster()

```python
    def goster(self):
        im = Image.fromarray(self.dizi)
        self.tk_resim = ImageTk.PhotoImage(im)
        self.resim_etiketi.config(image=self.tk_resim)
```

- numpy dizisini önce Pillow resmine, sonra Tkinter resmine çeviriyoruz. Sonra resim alanına koyuyoruz.
- Önemli tuzak: resmi `self.tk_resim` diye sınıfın içinde saklamak zorundayız. Sadece `tk_resim` deseydik fonksiyon bitince Python onu silerdi ve pencerede boş bir alan görürdük.

### uygula(fn)

```python
    def uygula(self, fn):
        self.dizi = fn(self.dizi)
        self.goster()
```

- Bütün filtre butonları bu fonksiyonu kullanıyor. Hangi filtrenin uygulanacağı `fn` olarak geliyor.
- Filtre güncel fotoğrafa uygulanıyor ve sonuç ekrana basılıyor. Filtreler üst üste birikiyor. Örneğin önce sepya sonra damga basılabiliyor.

### damgala()

```python
    def damgala(self):
        metin = self.damga_metni.get()
        self.dizi = F.damga(self.dizi, metin)
        self.goster()
```

- `.get()` yazı kutusundaki metni okuyor. Bu metni çekirdekteki `damga` fonksiyonuna gönderip sonucu gösteriyoruz.

### calistir()

```python
def calistir():
    kok = tk.Tk()
    Uygulama(kok)
    kok.mainloop()
```

- `tk.Tk()` ana pencereyi oluşturuyor.
- `Uygulama(kok)` pencerenin içini kuruyor.
- `mainloop()` olay döngüsünü başlatıyor. Pencere kapanana kadar program burada bekliyor.

### main.py

```python
from src.gui.uygulama import calistir

if __name__ == "__main__":
    calistir()
```

- Programın giriş noktası. Sadece arayüzü başlatıyor, asıl kod `src` içinde.
- `if __name__ == "__main__":` dosya direkt çalıştırılınca `calistir()` çalışsın demek. Başka bir dosya bunu import ederse pencere kendiliğinden açılmıyor.
- Çalıştırmak için proje klasöründe terminale `python main.py` yazıyoruz.

### Bu partta ne öğrendim?

- Tkinter ile pencere, buton, resim alanı ve yazı kutusu yapmayı.
- Buton tıklaması bir olay. `command` ile butona fonksiyon bağlanıyor.
- Çekirdek ve arayüz ayrı. Arayüz filtreleri bilmiyor, sadece çağırıyor. Geçen haftaki CLI ödevinde de aynı mantık vardı.

## 5. Part: Kaydırıcı, Aç, Sıfırla ve Kaydet (src/gui/uygulama.py)

Bu son partta uygulamayı tamamladım. Kendi fotoğrafını açıp kaydedebiliyorsun, orijinale geri dönebiliyorsun ve parlaklığı kaydırıcıyla canlı ayarlayabiliyorsun.

### import satırı eklendi

```python
from tkinter import filedialog
```

- `filedialog` Windows'taki "dosya aç" ve "farklı kaydet" pencerelerini açıyor.

### Fotoğrafın üç kopyası: orijinal, dizi, taban

```python
        self.orijinal = F.yukle("ornek/manzara.png")
        self.dizi = self.orijinal.copy()
        self.taban = self.orijinal.copy()
```

- `self.orijinal` açılan fotoğraf. Hiç değiştirilmiyor. Sıfırla'ya basınca buna dönüyoruz.
- `self.dizi` ekranda görünen hâl. Kaydet bunu kaydediyor.
- `self.taban` kaydırıcının üstüne bindiği hâl. Son uygulanan filtre veya damgadan sonraki fotoğraf. Aşağıda neden lazım olduğunu açıklıyorum.
- `.copy()` önemli. Kopyalamadan `self.dizi = self.orijinal` yazsaydık ikisi aynı diziyi gösterirdi. Birini değiştirince öbürü de değişirdi.

### Üst çubuğa yeni butonlar

```python
        self._buton_cubugu([
            ("Aç", self.ac),
            ("Sıfırla", self.sifirla),
            ("↻ Döndür", lambda: self.uygula(F.dondur)),
            ("⇄ Aynala", lambda: self.uygula(F.aynala)),
            ("Kaydet", self.kaydet),
        ])
```

- Aç, Sıfırla ve Kaydet ek bir bilgiye ihtiyaç duymadığı için `lambda` olmadan direkt fonksiyonun adını veriyoruz.

### Kaydırıcı

```python
        self.kaydirici = tk.Scale(kok, from_=-100, to=100,
                                  orient="horizontal", command=self.kaydir)
        self.kaydirici.pack()
```

- `Scale` sürüklenebilen bir kaydırıcı. Değeri -100 ile 100 arasında.
- `orient="horizontal"` yatay olmasını sağlıyor.
- `command=self.kaydir` butonlardan farklı çalışıyor. Kaydırıcı her oynadığında `kaydir` çağrılıyor. Bu yüzden sürüklerken fotoğrafın değiştiğini anında görüyoruz.

### kaydir(deger) ve "taban" neden lazım?

```python
    def kaydir(self, deger):
        self.dizi = F.parlaklik(self.taban, int(deger))
        self.goster()
```

- Tkinter kaydırıcının değerini metin olarak gönderiyor. `int(deger)` ile sayıya çeviriyoruz.
- Parlaklığı `self.dizi` üstüne değil hep `self.taban` üstüne ekliyoruz. Neden? Kaydırıcıyı 0'dan 50'ye sürüklerken fonksiyon 1, 2, 3... 50 için ayrı ayrı çağrılıyor. Her seferinde ekrandaki fotoğrafa eklesek 1+2+3+...+50 birikirdi ve fotoğraf bembeyaz olurdu.
- Taban sabit kaldığı için sonuç hep "taban + kaydırıcının şu anki değeri" oluyor. Kaydırıcıyı geri çekince fotoğraf da geri kararıyor.

### uygula(fn) güncellendi

```python
    def uygula(self, fn):
        self.dizi = fn(self.dizi)
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()
```

- Filtre uygulandıktan sonra yeni hâli taban yapıyoruz. Kaydırıcı artık bunun üstüne çalışıyor.
- `self.kaydirici.set(0)` kaydırıcıyı sıfıra çekiyor. Parlaklık ayarı zaten yeni tabanın içinde olduğu için tekrar eklenmesin.

### damgala() kısaldı

```python
    def damgala(self):
        metin = self.damga_metni.get()
        self.uygula(lambda d: F.damga(d, metin))
```

- Damga da bir filtre gibi tabanı güncellemeli. Aynı satırları tekrar yazmak yerine `uygula` fonksiyonunu kullandım.

### ac()

```python
    def ac(self):
        yol = filedialog.askopenfilename()
        if yol:
            self.orijinal = F.yukle(yol)
            self.sifirla()
```

- `askopenfilename()` dosya seçme penceresini açıyor ve seçilen dosyanın yolunu veriyor.
- Kullanıcı İptal'e basarsa boş metin geliyor. `if yol:` bu durumda hiçbir şey yapmamak için.
- Yeni fotoğrafı orijinal yapıp `sifirla()` çağırıyoruz. Böylece dizi, taban ve kaydırıcı da ayarlanıyor.

### sifirla()

```python
    def sifirla(self):
        self.dizi = self.orijinal.copy()
        self.taban = self.orijinal.copy()
        self.kaydirici.set(0)
        self.goster()
```

- Bütün filtreleri geri alıp fotoğrafı açıldığı hâline döndürüyor. Taban da orijinale dönüyor, kaydırıcı sıfırlanıyor.

### kaydet()

```python
    def kaydet(self):
        yol = filedialog.asksaveasfilename(defaultextension=".png")
        if yol:
            F.kaydet(self.dizi, yol)
```

- `asksaveasfilename` "farklı kaydet" penceresini açıyor. `defaultextension=".png"` dosya adının sonuna uzantı yazılmazsa .png eklenmesini sağlıyor.
- Ekranda ne görünüyorsa (`self.dizi`) çekirdekteki `kaydet` fonksiyonuyla dosyaya yazılıyor.

### Bu partta ne öğrendim?

- Kaydırıcı her harekette fonksiyonu çağırıyor. Sonucun birikmemesi için sabit bir taban üstüne hesaplamak gerekiyor.
- Fotoğrafın birden fazla kopyasını tutmak (orijinal, dizi, taban) geri alma ve sıfırlama işlerini kolaylaştırıyor.
- `.copy()` kullanmazsak iki değişken aynı diziyi paylaşıyor.

## Sonuç

Uygulama tamamlandı. `python main.py` ile açılıyor. Fotoğraf açılıyor, filtreler uygulanıyor, damga basılıyor, parlaklık ayarlanıyor ve sonuç kaydediliyor. Çekirdek (islemler.py) ile arayüz (uygulama.py) ayrı olduğu için yeni bir filtre eklemek iki adım: islemler.py'ye fonksiyonu yaz, uygulama.py'deki listeye bir buton satırı ekle.

## Ek Görev: Boya Kovası - `boya-kovasi` branch'i

Fotoğrafta bir yere tıklayınca o noktadan başlayıp rengi benzer olan bütün komşu pikselleri kırmızıya boyuyor. Paint'teki boya kovası gibi.

### Fikir: graf gezme (BFS)

Her pikseli bir düğüm, sağ, sol, üst ve alt komşularını da ona bağlı düğümler gibi düşünüyoruz. Tıklanan pikselden başlayıp kuyruk yardımıyla komşulara yayılıyoruz. Buna BFS (genişlik öncelikli arama) deniyor.

İlk akla gelen yöntem özyineleme (fonksiyonun kendini çağırması). Ama büyük bir alanı boyarken binlerce kez iç içe çağrı oluyor. Python'un özyineleme sınırı yaklaşık 1000 olduğu için program `RecursionError` ile çöküyor. Bu yüzden kuyruklu (iteratif) yöntem kullandım.

### import

```python
from collections import deque
```

- `deque` iki ucundan hızlı ekleme ve çıkarma yapılabilen bir liste. Kuyruk olarak kullanıyoruz. Normal listede `pop(0)` yavaş, `deque`'de `popleft()` hızlı.

### boya_kovasi(d, x, y, renk, tolerans=40)

```python
    h, w = d.shape[0], d.shape[1]
    baslangic = d[y, x].astype(int)
    benzer = np.abs(d.astype(int) - baslangic).max(axis=2) <= tolerans
```

- Dikkat: numpy'de önce satır (y), sonra sütun (x) yazılıyor. Bu yüzden `d[y, x]`.
- `baslangic` tıklanan pikselin rengi.
- `benzer` her piksel için "rengi başlangıç rengine yeterince yakın mı" bilgisini tutan True/False tablosu. Her kanaldaki farkın en büyüğü toleranstan küçükse True.
- Bu tabloyu en başta numpy ile bir kere hesaplıyoruz. Böylece döngü içinde her piksel için tekrar hesap yapmıyoruz ve boyama çok hızlanıyor.

```python
    sonuc = d.copy()
    ziyaret = np.zeros((h, w), dtype=bool)
    kuyruk = deque()
    kuyruk.append((x, y))
    ziyaret[y, x] = True
```

- `sonuc` boyanmış fotoğraf. Orijinali bozmamak için kopyasını alıyoruz.
- `ziyaret` (ziyaret edildi matrisi) hangi piksellere baktığımızı tutuyor. Bu olmasa aynı pikseller tekrar tekrar kuyruğa girer ve döngü bitmez.
- Kuyruğa ilk olarak tıklanan pikseli koyuyoruz.

```python
    while kuyruk:
        cx, cy = kuyruk.popleft()
        sonuc[cy, cx] = renk
        for nx, ny in [(cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)]:
            if 0 <= nx < w and 0 <= ny < h:
                if not ziyaret[ny, nx] and benzer[ny, nx]:
                    ziyaret[ny, nx] = True
                    kuyruk.append((nx, ny))
    return sonuc
```

- Kuyruk boşalana kadar dönüyoruz. Her turda kuyruğun başındaki pikseli alıp boyuyoruz.
- Sonra 4 komşusuna bakıyoruz: sağ, sol, alt, üst.
- Komşu fotoğrafın dışındaysa atlıyoruz. Daha önce ziyaret edilmediyse ve rengi benzerse ziyaret edildi diye işaretleyip kuyruğa ekliyoruz.
- `popleft` yerine `pop` kullansaydık kuyruk değil yığın olurdu ve bu DFS olurdu. Sonuç aynı çıkar, sadece boyama sırası değişir.

### Arayüz

Resim alanına fare tıklamasını bağladım:

```python
        self.resim_etiketi.bind("<Button-1>", self.boya)
```

- `bind` bir olayı fonksiyona bağlıyor. `<Button-1>` farenin sol tuşu. Butonlardaki `command` ile aynı mantık.

```python
    def boya(self, olay):
        x, y = olay.x, olay.y
        h, w = self.dizi.shape[0], self.dizi.shape[1]
        if 0 <= x < w and 0 <= y < h:
            self.uygula(lambda d: F.boya_kovasi(d, x, y, (255, 0, 0)))
```

- `olay.x` ve `olay.y` tıklanan noktanın resim alanındaki koordinatları.
- Resim alanının ince bir kenarlığı var. Tam kenara tıklanınca koordinat fotoğrafın dışına çıkabiliyor. `if` bunu engelliyor.
- Boyama da bir filtre gibi `uygula` ile yapılıyor. Böylece Sıfırla ve kaydırıcı onunla da çalışıyor.

### Ne öğrendim?

- Pikseller graf gibi düşünülebiliyor. Boya kovası birebir BFS.
- Derin özyineleme Python'da çöküyor. Kuyrukla yazılan iteratif yöntem çökmüyor.
- Ziyaret edildi matrisi olmazsa gezinme sonsuz döngüye giriyor.

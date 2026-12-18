import tkinter as tk
from tkinter import filedialog

from PIL import Image, ImageTk

from src.core import islemler as F


class Uygulama:
    def __init__(self, kok):
        self.kok = kok
        kok.title("Mini Foto Filtre")

        self.orijinal = F.yukle("ornek/manzara.png")
        self.dizi = self.orijinal.copy()
        self.taban = self.orijinal.copy()
        self.hist_tuval = None

        self._buton_cubugu([
            ("Aç", self.ac),
            ("Sıfırla", self.sifirla),
            ("↻ Döndür", lambda: self.uygula(F.dondur)),
            ("⇄ Aynala", lambda: self.uygula(F.aynala)),
            ("Kaydet", self.kaydet),
        ])

        self.resim_etiketi = tk.Label(kok)
        self.resim_etiketi.pack()

        self._buton_cubugu([
            ("Gri", lambda: self.uygula(F.gri)),
            ("Parlak +", lambda: self.uygula(lambda d: F.parlaklik(d, 40))),
            ("Negatif", lambda: self.uygula(F.negatif)),
        ])
        self._buton_cubugu([
            ("Eşikle", lambda: self.uygula(lambda d: F.esik(d, 128))),
            ("Sepya", lambda: self.uygula(F.sepya)),
            ("Bulanık", lambda: self.uygula(lambda d: F.bulanik(d, 3))),
            ("Kenar", lambda: self.uygula(F.kenar)),
            ("Keskinleştir", lambda: self.uygula(F.keskinlestir)),
            ("Histogram", self.histogram_ac),
        ])

        cerceve = tk.Frame(kok)
        cerceve.pack()
        self.damga_metni = tk.Entry(cerceve, width=24)
        self.damga_metni.insert(0, "© Adınız")
        self.damga_metni.pack(side="left")
        tk.Button(cerceve, text="Damgala", command=self.damgala).pack(side="left")

        self.kaydirici = tk.Scale(kok, from_=-100, to=100,
                                  orient="horizontal", command=self.kaydir)
        self.kaydirici.pack()

        self.goster()

    def _buton_cubugu(self, butonlar):
        cerceve = tk.Frame(self.kok)
        cerceve.pack()
        for yazi, komut in butonlar:
            tk.Button(cerceve, text=yazi, command=komut).pack(side="left")

    def goster(self):
        im = Image.fromarray(self.dizi)
        self.tk_resim = ImageTk.PhotoImage(im)
        self.resim_etiketi.config(image=self.tk_resim)
        self.histogram_ciz()

    def uygula(self, fn):
        self.dizi = fn(self.dizi)
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()

    def damgala(self):
        metin = self.damga_metni.get()
        self.uygula(lambda d: F.damga(d, metin))

    def histogram_ac(self):
        pencere = tk.Toplevel(self.kok)
        pencere.title("Histogram")
        self.hist_tuval = tk.Canvas(pencere, width=512, height=200, bg="white")
        self.hist_tuval.pack()
        self.histogram_ciz()

    def histogram_ciz(self):
        if self.hist_tuval is None or not self.hist_tuval.winfo_exists():
            return
        sayilar = F.histogram(self.dizi)
        en_buyuk = sayilar.max()
        self.hist_tuval.delete("all")
        for i in range(256):
            boy = sayilar[i] / en_buyuk * 200
            self.hist_tuval.create_rectangle(i * 2, 200 - boy, i * 2 + 2, 200,
                                             fill="black")

    def kaydir(self, deger):
        self.dizi = F.parlaklik(self.taban, int(deger))
        self.goster()

    def ac(self):
        yol = filedialog.askopenfilename()
        if yol:
            self.orijinal = F.yukle(yol)
            self.sifirla()

    def sifirla(self):
        self.dizi = self.orijinal.copy()
        self.taban = self.orijinal.copy()
        self.kaydirici.set(0)
        self.goster()

    def kaydet(self):
        yol = filedialog.asksaveasfilename(defaultextension=".png")
        if yol:
            F.kaydet(self.dizi, yol)


def calistir():
    kok = tk.Tk()
    Uygulama(kok)
    kok.mainloop()

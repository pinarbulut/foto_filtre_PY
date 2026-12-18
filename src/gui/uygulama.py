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

        self._buton_cubugu([
            ("Aç", self.ac),
            ("Sıfırla", self.sifirla),
            ("↻ Döndür", lambda: self.uygula(F.dondur)),
            ("⇄ Aynala", lambda: self.uygula(F.aynala)),
            ("Kaydet", self.kaydet),
        ])

        self.resim_etiketi = tk.Label(kok)
        self.resim_etiketi.pack()
        self.resim_etiketi.bind("<Button-1>", self.boya)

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

    def uygula(self, fn):
        self.dizi = fn(self.dizi)
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()

    def damgala(self):
        metin = self.damga_metni.get()
        self.uygula(lambda d: F.damga(d, metin))

    def boya(self, olay):
        x, y = olay.x, olay.y
        h, w = self.dizi.shape[0], self.dizi.shape[1]
        if 0 <= x < w and 0 <= y < h:
            self.uygula(lambda d: F.boya_kovasi(d, x, y, (255, 0, 0)))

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

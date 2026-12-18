import tkinter as tk

from PIL import Image, ImageTk

from src.core import islemler as F


class Uygulama:
    def __init__(self, kok):
        self.kok = kok
        kok.title("Mini Foto Filtre")

        self.dizi = F.yukle("ornek/manzara.png")

        self._buton_cubugu([
            ("↻ Döndür", lambda: self.uygula(F.dondur)),
            ("⇄ Aynala", lambda: self.uygula(F.aynala)),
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
        ])

        cerceve = tk.Frame(kok)
        cerceve.pack()
        self.damga_metni = tk.Entry(cerceve, width=24)
        self.damga_metni.insert(0, "© Adınız")
        self.damga_metni.pack(side="left")
        tk.Button(cerceve, text="Damgala", command=self.damgala).pack(side="left")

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
        self.goster()

    def damgala(self):
        metin = self.damga_metni.get()
        self.dizi = F.damga(self.dizi, metin)
        self.goster()


def calistir():
    kok = tk.Tk()
    Uygulama(kok)
    kok.mainloop()

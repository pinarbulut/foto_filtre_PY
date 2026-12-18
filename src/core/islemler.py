from collections import deque

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def yukle(yol):
    return np.array(Image.open(yol).convert("RGB"))


def kaydet(d, yol):
    Image.fromarray(d.astype(np.uint8)).save(yol)


def gri(d):
    g = 0.299 * d[:, :, 0] + 0.587 * d[:, :, 1] + 0.114 * d[:, :, 2]
    g = g.astype(np.uint8)
    return np.stack([g, g, g], axis=2)


def parlaklik(d, miktar):
    sonuc = d.astype(np.int16) + miktar
    return np.clip(sonuc, 0, 255).astype(np.uint8)


def negatif(d):
    return (255 - d).astype(np.uint8)


def esik(d, t=128):
    g = gri(d)[:, :, 0]
    bw = np.where(g >= t, 255, 0).astype(np.uint8)
    return np.stack([bw, bw, bw], axis=2)


def sepya(d):
    r, g, b = d[:, :, 0], d[:, :, 1], d[:, :, 2]
    yr = 0.393 * r + 0.769 * g + 0.189 * b
    yg = 0.349 * r + 0.686 * g + 0.168 * b
    yb = 0.272 * r + 0.534 * g + 0.131 * b
    out = np.stack([yr, yg, yb], axis=2)
    return np.clip(out, 0, 255).astype(np.uint8)


def bulanik(d, yaricap=3):
    im = Image.fromarray(d).filter(ImageFilter.GaussianBlur(yaricap))
    return np.array(im)


def kenar(d):
    im = Image.fromarray(d).convert("L").filter(ImageFilter.FIND_EDGES)
    k = np.array(im).astype(np.uint8)
    return np.stack([k, k, k], axis=2)


def keskinlestir(d):
    im = Image.fromarray(d).filter(ImageFilter.SHARPEN)
    return np.array(im)


def dondur(d):
    return np.rot90(d, k=-1).copy()


def aynala(d):
    return np.fliplr(d).copy()


def damga(d, metin="© Foto Filtre"):
    im = Image.fromarray(d.astype(np.uint8)).convert("RGBA")
    h, w = d.shape[0], d.shape[1]
    punto = max(14, w // 16)
    try:
        font = ImageFont.truetype("arialbd.ttf", punto)
    except OSError:
        font = ImageFont.load_default()

    katman = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ciz = ImageDraw.Draw(katman)
    sol, ust, sag, alt = ciz.textbbox((0, 0), metin, font=font)
    tw, th = sag - sol, alt - ust
    pay = punto // 3
    x, y = w - tw - 2 * pay - 6, h - th - 2 * pay - 6
    ciz.rectangle([x - pay, y - pay, x + tw + pay, y + th + pay],
                  fill=(0, 0, 0, 110))
    ciz.text((x - sol, y - ust), metin, fill=(255, 255, 255, 235), font=font)
    return np.array(Image.alpha_composite(im, katman).convert("RGB"))


def boya_kovasi(d, x, y, renk, tolerans=40):
    h, w = d.shape[0], d.shape[1]
    baslangic = d[y, x].astype(int)
    benzer = np.abs(d.astype(int) - baslangic).max(axis=2) <= tolerans

    sonuc = d.copy()
    ziyaret = np.zeros((h, w), dtype=bool)
    kuyruk = deque()
    kuyruk.append((x, y))
    ziyaret[y, x] = True

    while kuyruk:
        cx, cy = kuyruk.popleft()
        sonuc[cy, cx] = renk
        for nx, ny in [(cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)]:
            if 0 <= nx < w and 0 <= ny < h:
                if not ziyaret[ny, nx] and benzer[ny, nx]:
                    ziyaret[ny, nx] = True
                    kuyruk.append((nx, ny))
    return sonuc

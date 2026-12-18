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


def sobel(d):
    g = gri(d)[:, :, 0].astype(np.float32)
    kx = np.array([[-1, 0, 1],
                   [-2, 0, 2],
                   [-1, 0, 1]])
    ky = np.array([[-1, -2, -1],
                   [0, 0, 0],
                   [1, 2, 1]])

    p = np.pad(g, 1, mode="edge")
    h, w = g.shape
    gx = np.zeros((h, w))
    gy = np.zeros((h, w))
    for i in range(3):
        for j in range(3):
            gx += kx[i, j] * p[i:i + h, j:j + w]
            gy += ky[i, j] * p[i:i + h, j:j + w]

    k = np.clip(np.sqrt(gx ** 2 + gy ** 2), 0, 255).astype(np.uint8)
    return np.stack([k, k, k], axis=2)

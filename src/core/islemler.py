import numpy as np
from PIL import Image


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

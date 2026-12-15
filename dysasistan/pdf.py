"""Taranan sayfaları tek PDF'te birleştirme.

PDF burada yazılır, PIL yalnızca sayfaları kodlar. PIL'in çok sayfalı PDF kaydı
bütün sayfaları bellekte tutar (200 dpi renkli 100 sayfada ~1,5 GB); sayfa sayfa
ekleme kipi (append=True) ise Pillow 12'de beşinci sayfada "trailer loop found"
hatası veriyor. Burada her sayfa kodlanıp dosyaya yazılır ve bellekten bırakılır.
"""

import io
import os
import shutil
import zlib

from PIL import Image

JPEG_KALITESI = 75      # PIL'in PDF kaydındaki varsayılanla aynı


def _sayfa_verisi(g):
    """(genişlik, yükseklik, sözlük girdileri, akış verisi) — PDF görüntü nesnesi için."""
    if g.mode == "1":
        # siyah-beyaz: satır başına bayt sınırlı bitler; PIL'de de PDF'te de 1 = beyaz
        return g.size, "/ColorSpace /DeviceGray /BitsPerComponent 1 /Filter /FlateDecode", \
            zlib.compress(g.tobytes(), 9)
    if g.mode not in ("L", "RGB"):
        g = g.convert("RGB")
    tampon = io.BytesIO()
    g.save(tampon, "JPEG", quality=JPEG_KALITESI)
    renk = "/DeviceGray" if g.mode == "L" else "/DeviceRGB"
    return g.size, "/ColorSpace %s /BitsPerComponent 8 /Filter /DCTDecode" % renk, tampon.getvalue()


class _PdfYazici:
    """En sade PDF 1.4: her sayfada sayfayı kaplayan tek bir görüntü."""

    SAYFALAR = 2        # sayfa ağacının nesne numarası; en sonda yazılır

    def __init__(self, f):
        self.f = f
        self.konumlar = {}
        self.sonraki = 3
        self.sayfalar = []
        f.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")

    def _nesne(self, no, govde, akis=None):
        self.konumlar[no] = self.f.tell()
        self.f.write(b"%d 0 obj\n" % no)
        if akis is None:
            self.f.write(govde.encode("ascii") + b"\nendobj\n")
        else:
            self.f.write(b"<< %s /Length %d >>\nstream\n" % (govde.encode("ascii"), len(akis)))
            self.f.write(akis)
            self.f.write(b"\nendstream\nendobj\n")

    def _yeni(self):
        no = self.sonraki
        self.sonraki += 1
        return no

    def sayfa_ekle(self, g, dpi):
        (gen, yuk), sozluk, veri = _sayfa_verisi(g)
        gen_pt, yuk_pt = gen * 72.0 / dpi, yuk * 72.0 / dpi
        resim, icerik, sayfa = self._yeni(), self._yeni(), self._yeni()
        self._nesne(resim, "/Type /XObject /Subtype /Image /Width %d /Height %d %s" % (gen, yuk, sozluk), veri)
        self._nesne(icerik, "", ("q %.2f 0 0 %.2f 0 0 cm /Im0 Do Q" % (gen_pt, yuk_pt)).encode("ascii"))
        self._nesne(sayfa, "<< /Type /Page /Parent %d 0 R /MediaBox [0 0 %.2f %.2f] "
                           "/Resources << /XObject << /Im0 %d 0 R >> >> /Contents %d 0 R >>"
                    % (self.SAYFALAR, gen_pt, yuk_pt, resim, icerik))
        self.sayfalar.append(sayfa)

    def bitir(self):
        self._nesne(self.SAYFALAR, "<< /Type /Pages /Kids [%s] /Count %d >>"
                    % (" ".join("%d 0 R" % s for s in self.sayfalar), len(self.sayfalar)))
        self._nesne(1, "<< /Type /Catalog /Pages %d 0 R >>" % self.SAYFALAR)
        xref = self.f.tell()
        adet = self.sonraki
        self.f.write(b"xref\n0 %d\n0000000000 65535 f \n" % adet)
        for no in range(1, adet):
            self.f.write(b"%010d 00000 n \n" % self.konumlar[no])
        self.f.write(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (adet, xref))


def sayfalardan_pdf(sayfalar, cikti, dpi=200):
    """Görüntü dosyalarını sırasıyla tek PDF'e yazar. Renkli/gri sayfalar JPEG,
    siyah-beyaz sayfalar sıkıştırılmış bit olarak gömülür. Bellekte aynı anda
    yalnızca bir sayfa durur."""
    if not sayfalar:
        raise ValueError("sayfa yok")
    gecici = cikti + ".yapiliyor"
    try:
        with open(gecici, "wb") as f:
            yazici = _PdfYazici(f)
            for yol in sayfalar:
                with Image.open(yol) as g:
                    g.load()
                    yazici.sayfa_ekle(g, float(dpi))
            yazici.bitir()
        os.replace(gecici, cikti)
    except BaseException:
        if os.path.exists(gecici):
            os.remove(gecici)
        raise
    return cikti


def gecici_temizle(sayfalar):
    dizinler = {os.path.dirname(s) for s in sayfalar}
    for d in dizinler:
        if os.path.basename(d).startswith("dys-tarama-"):
            shutil.rmtree(d, ignore_errors=True)

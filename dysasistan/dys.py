"""DYS dosya API istemcisi (orijinaldeki FileApiClient).

Yükleme : POST {apiUrl}upload/save   gövde {data: base64, fileName, contentType}
İndirme : GET  {apiUrl}data/{fileId}/download
Her iki istekte Authorization başlığı DYS'nin verdiği token'dır.

apiUrl istekle gelir. Orijinal her adrese gönderir; burada yalnızca https ve izin
verilen alan adları (varsayılan *.saglik.gov.tr) kabul edilir. Böylece istek bir
şekilde izinli bir sayfadan gelse bile taranan evrak ve token başka bir sunucuya
gönderilemez.
"""

import base64
import fnmatch
import json
import os
import ssl
import urllib.parse
import urllib.request

VARSAYILAN_API = "https://testebys.saglik.gov.tr/api/file/"   # orijinaldeki varsayılan
ZAMAN_ASIMI = 120


class TokenHatasi(ValueError):
    pass


class AdresHatasi(ValueError):
    """apiUrl izin verilen bir https adresi değil."""


def _baglam():
    # SBA iç sertifikaları sistem deposuna (ca-certificates) eklenmiş olmalı
    ca = os.environ.get("DYS_ASISTAN_CA")
    return ssl.create_default_context(cafile=ca) if ca else ssl.create_default_context()


def api_adresi(api_url, izinli_alanlar):
    """DYS'nin gönderdiği apiUrl'ü denetler ve '/' ile biten biçimini döndürür.
    izinli_alanlar: ["*.saglik.gov.tr"] gibi alan adı desenleri."""
    api = (api_url or VARSAYILAN_API).strip()
    try:
        parca = urllib.parse.urlsplit(api)
        alan = (parca.hostname or "").lower()
        parca.port      # geçersiz port ValueError verir
    except ValueError:
        raise AdresHatasi(api)
    if parca.scheme.lower() != "https" or not alan or parca.username or parca.password:
        raise AdresHatasi(api)
    if not any(fnmatch.fnmatchcase(alan, d.strip().lower()) for d in izinli_alanlar or []):
        raise AdresHatasi(api)
    return api if api.endswith("/") else api + "/"


def _api(api_url):
    api = api_url or VARSAYILAN_API
    return api if api.endswith("/") else api + "/"


def yukle(api_url, token, yol, ac=urllib.request.urlopen):
    """PDF'i DYS'ye gönderir; sunucunun yanıt gövdesini metin olarak döndürür."""
    if not token:
        raise TokenHatasi("Token is invalid or empty")
    with open(yol, "rb") as f:
        veri = base64.b64encode(f.read()).decode("ascii")
    govde = json.dumps({"data": veri.strip(), "fileName": os.path.basename(yol),
                        "contentType": "application/pdf"}).encode("utf-8")
    istek = urllib.request.Request(_api(api_url) + "upload/save", data=govde, method="POST", headers={
        "Authorization": token, "Content-Type": "application/json", "Accept": "application/json"})
    with ac(istek, timeout=ZAMAN_ASIMI, context=_baglam()) as yanit:
        return yanit.read().decode("utf-8", "replace")


def indir(api_url, token, dosya_kimligi, ac=urllib.request.urlopen):
    """(icerik_bayt, content_type) döndürür."""
    if not token:
        raise TokenHatasi("Token is invalid or empty")
    kimlik = urllib.parse.quote(str(dosya_kimligi), safe="")     # yol parçası olarak kaçır
    istek = urllib.request.Request(_api(api_url) + "data/%s/download" % kimlik, method="GET",
                                   headers={"Authorization": token})
    with ac(istek, timeout=ZAMAN_ASIMI, context=_baglam()) as yanit:
        return yanit.read(), yanit.headers.get("content-type", "")

# Değişiklikler

## 0.1.3 — 2026-12-16

- Taranan sayfalar PDF'e tek tek yazılır; bellekte aynı anda yalnızca bir
  sayfa durur. 200 dpi renkli 100 sayfalık bir belge önceden ~1,5 GB bellek
  tutuyordu. PDF görünümü ve dosya boyutu değişmedi.
- Taranan belge yalnızca https ile ve `AllowedApiHosts` ayarındaki alan
  adlarına (öntanımlı `*.saglik.gov.tr`) yüklenir; yazdırılacak belgenin
  indirilmesinde de aynı denetim yapılır. İndirmede dosya kimliği adrese
  kaçırılarak eklenir.

## 0.1.2 — 2026-12-15

Tarama ve kurulumda sahadan gelen sorunlara düzeltmeler.

- Tarayıcının seçenekleri bir kez okunamazsa (cihaz meşgul, zaman aşımı) bu
  durum artık saklanmaz; sonraki taramada yeniden okunur. Önceden Canon
  DR-C225 gibi cihazlarda sayfa boyu ayarlanmıyor ve tarama, program yeniden
  başlatılana kadar "rounded value of br-y" hatasıyla başarısız oluyordu.
- Oturum açılışında ağ henüz hazır değilken bulunan boş tarayıcı listesi 2
  dakika yerine 10 saniye tutulur; DYS listede olmayan bir tarayıcı isterse
  liste yeniden aranır.
- Besleyiciden toplu taramada süre sınırı 3 dakikadan 15 dakikaya çıktı;
  uzun destelerde tarama yarıda kesilmez.
- Tarama hata verirse taranmış sayfalar geçici klasörde bırakılmaz.
- `gunluk.txt` en fazla 1 MB olur, 2 eski kopya tutulur.
- `install.sh` GitHub API'sini kullanmaz; kurumda çok sayıda bilgisayar aynı
  IP'den kurulum yaptığında API sınırına takılmaz. Sertifika ve bağlantı
  hatalarında anlaşılır ileti verir.

## 0.1.1 — 2026-10-19

Canon DR-C225 gibi besleyicili tarayıcılarda tarama.

- Besleyicili tarayıcılar (Canon DR-C225 gibi camsız cihazlar): sayfa boyu
  A4'e ayarlanır, besleyicideki sayfalar tek seferde taranır, besleyici
  boşsa anlaşılır ileti verilir. Önceden "rounded value of br-y from 297 to
  279.364" iletisiyle tarama başarısız oluyordu.
- Gri ya da siyah-beyaz taramada SANE sürücüsü çöken cihazlar (Canon
  DR-C225 / canon_dr, SANE 1.3.1) renkli taranır ve sayfa yazılımda istenen
  kipe çevrilir. Cihaz hatırlanır; sonraki taramalar doğrudan renkli yapılır.
- Kağıt sıkışması, boş besleyici, açık kapak, meşgul cihaz ve izin hataları
  DYS'de Türkçe iletiyle gösterilir; kağıt sıkıştığında tarama yinelenmez.
- Tarama alanı her cihazda cihazın sınırına kırpılır.
- Hata iletisinde scanimage'ın bilgi satırları yerine asıl hata gösterilir;
  her başarısızlıkta tarama en az seçenekle yeniden denenir.
- Tanılama aracı (`tools/dys-tani.sh`): tarayıcı sorunlarının olası
  sebeplerini inceler, sonucu `~/dys-tani.txt` dosyasına yazar.

## 0.1.0 — 2026-10-17

İlk sürüm.

- DYS'nin yerel yardımcıyla konuştuğu adresler (`http://localhost:62222`):
  `IsAlive`, `GetActiveScanners`, `StartScan`, `GetAllFileInfos`, `OpenPdf`,
  `OpenDirectory`, `DeletePdf`, `UploadPdf`, `GetActivePrinters`,
  `StartPrint`. Yanıtlar, durum kodları ve Türkçe iletiler Windows'taki
  yardımcıyla aynı.
- SANE ile tarama: USB, eSCL, AirScan ve WSD cihazları. Aynı cihazın
  birden çok arka uçta görünmesi tekilleştirilir; eSCL tercih edilir.
- Çok sayfalı tarama ("bir sayfa daha?"), belge besleyici (ADF) desteği,
  A4 / A5 / tüm alan seçimi, çözünürlük ve renk ayarı. Cihaz bir seçeneği
  reddederse tarama en az seçenekle yinelenir.
- Taranan sayfalar tek PDF'te birleşir ve DYS'ye yüklenir.
- CUPS ile belge ve barkod etiketi (72×36 mm, Code 128) yazdırma; yazıcı ve
  kopya seçim penceresi.
- Sistem çekmecesi simgesi, ayarlar penceresi, oturum açılışında başlama.
- Güvenlik: yalnızca `127.0.0.1`, yalnızca `*.saglik.gov.tr` kaynakları,
  dosya işlemleri yalnızca tarama klasöründe, token diske yazılmaz.
- `tools/sahte_dys.html`: DYS olmadan deneme sayfası.

# Adım Adım Gösterici

🇹🇷 **Türkçe** | 🇬🇧 [English](README.en.md)

Sürüm 1.0.0 · [GPL-3.0-only](LICENSE)

## 📥 İndirme ve Kurulum

[![DEB Paketini İndir](https://img.shields.io/badge/DEB_Paketini_İndir-v1.0.0-2ea44f?style=for-the-badge&logo=debian&logoColor=white)](https://github.com/uygunerdemm/AdimAdimGosterici/releases/download/v1.0.0/adim-adim-gosterici_1.0.0_all.deb)

**[adim-adim-gosterici_1.0.0_all.deb](https://github.com/uygunerdemm/AdimAdimGosterici/releases/download/v1.0.0/adim-adim-gosterici_1.0.0_all.deb)**

Pardus ETAP ve Debian için kurulum paketi.

İndirdiğiniz `.deb` dosyasına çift tıklayarak, varsa grafiksel paket yöneticisi üzerinden kurulumu gerçekleştirebilirsiniz.

[Tüm sürümleri görüntüle](https://github.com/uygunerdemm/AdimAdimGosterici/releases)

---

![Adım Adım Gösterici’de beş adımlık örnek kılavuz. Seçili adımda ETAPDF sayfa sayacına yapılan tıklama ve açılan tuş takımı görünüyor.](docs/adim-adim-gosterici-1.0.0.png)

## Adım Adım Gösterici Hakkında

Adım Adım Gösterici, bilgisayarda gerçekleştirdiğiniz işlemleri otomatik olarak görselli ve açıklamalı adım adım kullanım kılavuzlarına dönüştüren, Türkçe arayüze sahip açık kaynaklı bir Linux uygulamasıdır. İşlemlerinizi gerçekleştirirken gerekli görüntüleri ve açıklamaları oluşturur; sonrasında kılavuzu düzenleyebilir ve dışa aktarabilirsiniz.

## Özellikler

- Sağ ve sol fare tıklamalarını ayrı ayrı kaydetme, görüntüde tıklanan noktayı işaretleme ve otomatik yakın plan oluşturma.
- AT-SPI erişilebilirlik bilgileri aracılığıyla, mümkün olduğunda tıklanan öğeyi tanıma ve Türkçe adım açıklaması oluşturma.
- Uygun bir yeni pencere algılandığında, tıklama görüntüsünün yanında sonucunu gösterme.
- Klavye etkinliği algılandığında, yaklaşık 800 ms tuşa basılmamasının ardından etkin pencereden görüntü alma. Basılan tuşların değerleri kaydedilmez.
- Kayıt başlarken otomatik küçülme; duraklatma, devam etme ve bitirme.
- Kılavuz başlığını ve adım açıklamalarını düzenleme, adım silme ve silme işlemlerini geri alma veya yineleme.
- Tek başına açılabilen HTML, PDF (sayfa başına iki adım) ve PNG (tek uzun görsel) çıktıları.
- Kılavuzu oluşturmak için internet bağlantısı, bulut hizmeti veya yapay zekâ servisi gerektirmeyen yerel çalışma.

## Sistem gereksinimleri

Uygulamanın hedef ortamı **Pardus ETAP 25.2 / Debian 13, Cinnamon, X11** oturumudur. Wayland desteklenmez. Uygulama aşağıdaki bileşenleri kullanır:

- Python 3.10 veya üzeri
- GTK 3 ve PyGObject
- AT-SPI erişilebilirlik altyapısı
- X11 RECORD uzantısı ve python3-xlib
- Pillow, Cairo ve DejaVu yazı tipleri

Debian paketinin mimari alanı `all` olup herhangi bir işlemci mimarisinde çalıştığına dair kapsamlı bir test sonucu bulunmamaktadır.

## Kurulum

DEB paketini yukarıdaki bağlantıdan indirin. Pardus veya Debian tabanlı sistemlerde paketin bulunduğu klasörde bir uçbirim açın ve şu komutu çalıştırın:

```bash
sudo apt install ./adim-adim-gosterici_1.0.0_all.deb
```

APT, mevcut paket depolarından gerekli bağımlılıkları kurar. Bağımlılıkların henüz yüklenmediği bir sistemde kurulum sırasında internet bağlantısı gerekebilir.

Uygulamayı uygulama menüsündeki **Adım Adım Gösterici** girdisiyle veya aşağıdaki komutla açın:

```bash
adim-adim-gosterici
```

## Kullanım

1. Hassas bilgiler içeren pencereleri kapatın ve bildirimlerin ekranda görünmesini önleyin.
2. **Kaydı başlat** düğmesine basın ve uygulamanın otomatik olarak küçülmesini bekleyin.
3. Kılavuza dönüştürmek istediğiniz işlemleri gerçekleştirin.
4. Gerektiğinde uygulamayı görev çubuğundan açarak **Duraklat** veya **Devam et** düğmesini kullanın. Kayıt tamamlandığında **Bitir** düğmesine basın.
5. Kılavuz başlığını ve adım açıklamalarını inceleyip düzenleyin. Gereksiz adımları **Adımı sil** düğmesi veya adım listesindeki sağ tık menüsü ile kaldırın. Metin alanları dışında Ctrl+Z ve Ctrl+Y, silme işlemlerini geri almak ve yinelemek için kullanılabilir.
6. HTML, PDF veya PNG biçimini seçin, ardından **Kaydet** düğmesine basarak kılavuzunuzu kaydedin.

Kayıt sona erdikten sonra **Adım ekle** düğmesiyle mevcut kılavuza yeni kayıtlar eklenebilir.

## Gizlilik ve kişisel veriler

Uygulama X11 oturumundaki fare ve klavye etkinliğini kayıt sırasında izler. Tuş değerleri işlenmeden atılır; ancak ekrandaki yazılar, erişilebilirlik yoluyla alınan öğe adları, bildirimler ve diğer kişisel veya gizli bilgiler görüntülerde ya da açıklamalarda yer alabilir.

- Parola veya diğer hassas bilgileri girmeden önce kaydı duraklatın.
- Ekrandaki hassas bilgiler otomatik olarak sansürlenmez.
- Adımlar uygulama açıkken bellekte tutulur. Kaydedilen raporlar şifrelenmez.
- Paylaşmadan önce tüm görüntüleri ve açıklamaları kontrol edin; gerekirse hassas adımları silin.
- Uygulamayı yalnızca kayda izin verilen ekranlarda ve kişilerin gizliliğine saygı göstererek kullanın.

## Kaynak koddan paket oluşturma

Kaynak kodunu indirin veya Git ile yerel bilgisayarınıza alın:

```bash
git clone https://github.com/uygunerdemm/AdimAdimGosterici.git
cd AdimAdimGosterici
```

`dpkg-deb` komutunun kullanılabilir olduğu Debian tabanlı bir ortamda kaynak dizininde çalıştırın:

```bash
sh build.sh
```

Oluşacak paket: `adim-adim-gosterici_1.0.0_all.deb`.

Kaynak koddan doğrudan çalıştırmak için gerekli çalışma zamanı bağımlılıkları sistemde kurulu olmalıdır:

```bash
/usr/bin/python3 gui.py
```

## Bilinen sınırlamalar ve test durumu

- Öğe tanıma, uygulamanın sunduğu erişilebilirlik bilgilerine bağlıdır; bazı öğelerin adı alınamayabilir veya yanlış tanınabilir.
- İşlem kimliği (PID) bildirilmeyen pencereler atlanabilir. Gecikerek açılan pencereler veya uygulama içindeki tüm değişiklikler otomatik olarak yakalanmayabilir.
- Çift tıklamalar iki ayrı adım olarak kaydedilebilir.
- Tek PNG çıktısının yüksekliği 32.767 pikseli aşarsa HTML veya PDF biçimini seçin.
- 0.3.0 geliştirme sürümünde sanal X11 ortamında Nemo, uçbirim klavye etkinliği, adım geçmişi, dışa aktarma ve APT yükseltme simülasyonu test edilmiştir. 1.0.0 ilk genel yayındır; DEB paketinin veri arşivi 0.3.0 ile birebir aynıdır. Sürüm bilgisi dışında paket kontrol bilgileri değişmemiştir. 1.0.0 için ayrı çalışma zamanı testi yapılmamıştır.
- Fiziksel Cinnamon/X11 cihazında uçtan uca kullanım, çoklu monitör, kesirli ölçekleme, dokunmatik ekran ve farklı uygulamalarla kapsamlı uyumluluk doğrulanmamıştır.

## Geri bildirim

Hataları ve geliştirme önerilerini [GitHub Issues](https://github.com/uygunerdemm/AdimAdimGosterici/issues) üzerinden iletebilirsiniz. Bildirimlerde işletim sistemi, oturum türü, sürüm ve sorunu yeniden oluşturma adımlarını belirtmeniz faydalıdır. Kişisel veri veya gizli bilgi içeren ekran görüntülerini paylaşmayın.

Sürüm geçmişi için [CHANGELOG.md](CHANGELOG.md) dosyasına bakın.

## Geliştirici ve lisans

GNU Genel Kamu Lisansı, yalnızca sürüm 3 (GPL-3.0-only). Lisans metni kaynak kodla birlikte [LICENSE](LICENSE) dosyasında sunulur.

**Geliştirici:** [Erdem Uygun](https://github.com/uygunerdemm)

Yapay zekâ desteğiyle geliştirilmiştir.

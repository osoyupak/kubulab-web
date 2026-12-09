# Kubulab

Kubulab’ın WordPress’ten bağımsız, Türkçe ve İngilizce kurumsal sitesi. Sayfalar Python 3 ile statik HTML olarak üretilir.

## İçerik güncelleme

| İçerik | Kaynak |
| --- | --- |
| Ana sayfa metinleri, slider’daki proje sırası (`heroProjects`), hizmetler ve iletişim | `content/site.json` |
| Hakkımızda | `content/pages/about.html` |
| Proje başlığı, kategoriler, tarih ve galeri | `content/projects/<slug>/index.json` |
| Proje açıklaması | `content/projects/<slug>/body.html` |
| Blog başlığı, tarih, kategori, kapak ve özet | `content/posts/<slug>/index.json` |
| Blog yazısı | `content/posts/<slug>/body.html` |
| Görseller | `public/media/` |

Bir blog yazısı için `content/posts/` altında yeni bir klasör oluştur. Mevcut bir yazının iki dosyasını şablon olarak kullan. Klasör adı ve JSON’daki `slug` aynı olmalı. Tarihi `YYYY-MM-DD` biçiminde yaz. Blog listesi ve ana sayfadaki son yazılar tarih sırasıyla otomatik güncellenir. Bir görseli `public/media/` klasörüne ekleyip içerikte `/media/dosya-adi.webp` olarak kullan.

ChatGPT üzerinden düzenlemek için `osoyupak/kubulab-web` deposunu belirtip istenen değişikliği tarif et. Örneğin, “Bloga İngilizce bir PlayKubu duyurusu taslağı hazırla ve onayımdan sonra ekle.” Kaynak dosyalar Git geçmişinde sürümlenir.

## Dil sürümleri

İngilizce mevcut adreslerde, Türkçe aynı adreslerin `/tr/` önekiyle yayınlanır. Dil seçici ziyaretçiyi sayfanın diğer dildeki karşılığına taşır.

- Proje ve blog klasörlerinde `index.json` ve `body.html` İngilizceyi, `index.tr.json` ve `body.tr.html` Türkçeyi içerir. Türkçe JSON’da başlık ve kategorileri, blog için özet ve görsel açıklamasını gir. Adres, tarih ve görseller ortak dosyadan alınır.
- Kurumsal metinlerin Türkçe karşılıkları `content/site.tr.json` ve `content/pages/about.tr.html` içindedir. Menü ve düğme metinleri iki dil için `content/interface.json` dosyasından alınır.
- Yeni bir proje veya yazı eklerken iki dilin dosyalarını birlikte ekle.

## Derleme ve önizleme

```sh
python3 build.py
python3 -m http.server 8000 --directory dist
```

## GitHub Pages yayını

1. GitHub'da **Settings → Pages → Build and deployment** bölümünde **GitHub Actions** seç.
2. **Actions → Deploy Kubulab to GitHub Pages → Run workflow** ile `main` dalını yayımla. Sonraki güncellemelerde aynı iş akışını yeniden çalıştır.
3. İlk yayında GitHub Pages adresinde Türkçe ve İngilizce sayfaları, menüyü ve görselleri kontrol et. Derleme, GitHub'ın bildirdiği alt dizini bağlantılara otomatik uygular.

### kubulab.com alan adına geçiş

GitHub Pages ayarlarında özel alan adı olarak `kubulab.com` gir. Squarespace DNS panelinde kök alan adının web kayıtlarını GitHub Pages'e yönlendir. Mevcut e-posta kayıtlarını koru.

| Host | Tür | Değer |
| --- | --- | --- |
| `@` | A | `185.199.108.153` |
| `@` | A | `185.199.109.153` |
| `@` | A | `185.199.110.153` |
| `@` | A | `185.199.111.153` |
| `www` | CNAME | `osoyupak.github.io` |

Alan adı doğrulaması ve HTTPS ayarları için [GitHub Pages kılavuzuna](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site) bak. DNS doğrulamasından sonra **Enforce HTTPS** seçeneğini aç. Ardından iş akışını yeniden çalıştır. GitHub geçici adresinde sayfalar `noindex` içerir. Yapılandırılan adres `https://kubulab.com` olduğunda derleme bu etiketi yalnızca 404 sayfalarında tutar.

Geçişten önce eski WordPress adreslerinden korunacak veya yönlendirilecek olanları kontrol et.

## Taşıma kapsamı

Ana menüdeki kurumsal sayfalar, altı portföy projesi ve dokuz blog yazısı taşındı. Proje ve blog detaylarının WordPress’teki adres yolları korundu. Görseller kaynakta yerel olarak tutulur. Yayınevi sitesi, YouTube videosu, harita ve yazdırılabilir Dolunay ve Benekli kartları ilgili hizmetlere bağlantı verir. WordPress kategori ve etiket arşivleri, tema demo sayfaları ve yönetim verileri önizleme kapsamı dışındadır.

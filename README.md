# SearchPars

SearchPars, Pardus 25 GNOME üzerinde dosya içeriklerini aramayı, web sonuçlarını incelemeyi ve sistem komutlarına ulaşmayı sağlayan bir masaüstü uygulamasıdır. Yerel model Ollama üzerinden çalışır. Web aramaları internet bağlantısı gerektirir.

## Özellikler

- Yapay Zeka Sayesinde Gelişmiş Dosya Arama 
- Dahili web araması
- Sağ ayrıntı panelinde uzun yapay zekâ cevabı ve kaynaklar
- Ollama ve `qwen3.5:4b` ile bilgisayarda çalışan yerel yapay zekâ
- TXT, Markdown, kaynak kodu ve PDF içeriğinde arama
- Wi‑Fi, Bluetooth, ses, ekran görüntüsü ve ayarlar için sistem komutları

## Sistem gereksinimi

- Pardus 25 x86_64 Gnome
- İlk yapay zekâ kurulumu ve web sonuçları için internet bağlantısı

## Kurulum

1. En son SearchPars sürümünü [Sürümler bölümünden](https://github.com/MustafaSoyy/searchpars/releases/latest)
   açın.
2. İlgili sürümün Pardus ZIP paketini indirin. Örneğin 0.4.4 için `SearchPars_0.4.4_Pardus.zip` dosyasını indirin.
3. ZIP dosyasına sağ tıklayıp **Buraya çıkart** seçeneğini kullanın.
4. Çıkan klasörde terminal açın.
5. Kurucuyu çalıştırın.

```text
chmod +x kur.sh
./kur.sh
```

Başka bir paket veya geliştirme aracı kurmanız gerekmez. Kurucu gerekli Pardus
bağımlılıklarını, Ollama'yı ve `qwen3.5:4b` yapay zekâ modelini sırayla kurar.
Model indirme ilerlemesi terminalde görünür ve model doğrulanmadan kurulum
tamamlandı mesajı verilmez. Model yaklaşık 3,4 GB olduğu için ilk kurulum
internet hızına göre zaman alabilir.


## Kullanım

Uygulamalar menüsünden **SearchPars**'ı açın. Örnek sorgular:

```text
19:19 da çektiğim ekran görüntüsü
teknofest
Bluetooth aç
Bugünkü dolar kuru
Ali Koç 
```

## İlk çalıştırma kontrolü

1. `ollama list` çıktısında `qwen3.5:4b` modelini arayın.
2. Kişisel bilgi içermeyen bir TXT dosyasına benzersiz bir ifade yazın ve uygulamada bu ifadeyi arayın.
3. Web aramasını ayrı deneyin. Sorun bildirirken yerel dosya araması, model yanıtı veya web sonuçlarından hangisinin çalışmadığını belirtin.

## Dosya arama performansı

Anahtar sözcük içermeyen sorgularda dosyalar değişiklik tarihine göre sıralanır. Aynı tarihli sonuçlarda dosya yolu belirleyicidir. Son dosyalar ve uzantı filtresi için iki SQLite dizini kullanılır. Bu dizinler ek disk alanı ve yazma maliyeti getirir.

`python benchmark_metadata.py` komutu geçici bir veritabanında 50.000 sentetik kayıt oluşturur. İlk 20 PDF sonucunun aynı kaldığını denetler. Yerel ölçümde 21 sorgunun ortanca süresi dizinsiz 5,85 ms, dizinli 0,112 ms oldu. Sonuçlar dosya taraması ve tam metin araması sürelerini kapsamaz.

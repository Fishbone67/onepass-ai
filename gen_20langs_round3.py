#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第三轮：修复复合词残留（第一轮部分替换造成的混合文本）。"""
import re, os

BASE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(BASE, 'app')

# 每种语言的复合句与复合词最终版
FIX = {
'it': [
 ('Collaborazione agenti、動画制作からゲーム開発、Prodotto構築まで——AIに本当に働いてもらう。すべてひとつのワークスペースで。',
  'Dalla collaborazione tra agenti alla produzione video, dal game development alla creazione di prodotti — fai lavorare davvero l\'AI. Tutto in un unico workspace.'),
 ('AI画像Crea', 'Immagini AI'),
 ('AIProdotto開発', 'Sviluppo prodotti AI'),
],
'tr': [
 ('Ajan işbirliği、動画制作からゲーム開発、Ürün構築まで——AIに本当に働いてもらう。すべてひとつのワークスペースで。',
  'Ajan işbirliğinden video üretimine, oyun geliştirmeden ürün inşasına — AI\'ya gerçekten çalıştırın. Hepsi tek çalışma alanında.'),
 ('AI画像Oluştur', 'AI Görsel'),
 ('AIÜrün開発', 'AI ürün geliştirme'),
],
'id': [
 ('Kolaborasi agen、動画制作からゲーム開発、Produk構築まで——AIに本当に働いてもらう。すべてひとつのワークスペースで。',
  'Dari kolaborasi agen hingga produksi video, pengembangan game hingga pembangunan produk — buat AI benar-benar bekerja. Semua dalam satu ruang kerja.'),
 ('AI画像Buat', 'Gambar AI'),
 ('AIProduk開発', 'Pengembangan produk AI'),
],
'th': [
 ('การทำงานร่วมของเอเจนต์、動画制作からゲーム開発、ผลิตภัณฑ์構築まで——AIに本当に働いてもらう。すべてひとつのワークスペースで。',
  'จากการทำงานร่วมของเอเจนต์ ถึงการผลิตวิดีโอ การพัฒนาเกม และการสร้างผลิตภัณฑ์ — ให้ AI ทำงานจริง ทั้งหมดในพื้นที่เดียว'),
 ('AI画像สร้าง', 'ภาพ AI'),
 ('AIผลิตภัณฑ์開発', 'พัฒนาผลิตภัณฑ์ AI'),
],
'vi': [
 ('Phối hợp agent、動画制作からゲーム開発、Sản phẩm構築まで——AIに本当に働いてもらう。すべてひとつのワークスペースで。',
  'Từ phối hợp agent đến sản xuất video, phát triển game đến xây dựng sản phẩm — để AI thực sự làm việc. Tất cả trong một không gian.'),
 ('AI画像Sáng tạo', 'Ảnh AI'),
 ('AISản phẩm開発', 'Phát triển sản phẩm AI'),
],
'hi': [
 ('एजेंट सहयोग、動画制作からゲーム開発、प्रोडक्ट構築まで——AIに本当に働いてもらう。すべてひとつのワークスペースで。',
  'एजेंट सहयोग से वीडियो निर्माण, गेम डेवलपमेंट से प्रोडक्ट निर्माण तक — AI से सचमुच काम कराएँ। सब एक वर्कस्पेस में।'),
 ('AI画像बनाएँ', 'AI इमेज'),
 ('AIप्रोडक्ट開発', 'AI प्रोडक्ट डेवलपमेंट'),
],
'pl': [
 ('Współpraca agentów、動画制作からゲーム開発、Produkt構築まで——AIに本当に働いてもらう。すべてひとつのワークスペースで。',
  'Od współpracy agentów po produkcję wideo, od gier po tworzenie produktów — spraw, by AI naprawdę pracowała. Wszystko w jednym środowisku.'),
 ('AI画像Twórz', 'Obrazy AI'),
 ('AIProdukt開発', 'Rozwój produktów AI'),
],
'nl': [
 ('Agentsamenwerking、動画制作からゲーム開発、Product構築まで——AIに本当に働いてもらう。すべてひとつのワークスペースで。',
  'Van agentsamenwerking tot videoproductie, van game-ontwikkeling tot productbouw — laat AI écht werken. Alles in één werkruimte.'),
 ('AI画像Creëer', 'AI-beelden'),
 ('AIProduct開発', 'AI-productontwikkeling'),
],
'sv': [
 ('Agentsamarbete、動画制作からゲーム開発、Produkt構築まで——AIに本当に働いてもらう。すべてひとつのワークスペースで。',
  'Från agentsamarbete till videoproduktion, spelutveckling till produktbyggande — få AI att verkligen arbeta. Allt på en arbetsyta.'),
 ('AI画像Skapa', 'AI-bilder'),
 ('AIProdukt開発', 'AI-produktutveckling'),
],
'uk': [
 ('Співпраця агентів、動画制作からゲーム開発、Продукт構築まで——AIに本当に働いてもらう。すべてひとつのワークスペースで。',
  'Від співпраці агентів до відеовиробництва, розробки ігор і створення продуктів — змусіть ШІ справді працювати. Усе в одному просторі.'),
 ('AI画像Створення', 'Зображення ШІ'),
 ('AIПродукт開発', 'Розробка продуктів ШІ'),
],
}

for code, pairs in FIX.items():
    p = os.path.join(APP, f'{code}.html')
    html = open(p, encoding='utf-8').read()
    for old, new in pairs:
        html = html.replace(old, new)
    open(p, 'w', encoding='utf-8').write(html)
    body = re.sub(r'<(script|style)[\s\S]*?</\1>', '', html)
    leftover = [t.strip() for t in re.findall(r'>([^<>]+)<', body) if re.search(r'[ぁ-んァ-ヶ一-龠々]', t) and t.strip() not in ('中文','日本語')]
    print(code, 'OK' if not leftover else f'LEFTOVER {len(leftover)}: {leftover[:3]}')

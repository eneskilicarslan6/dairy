# DAiry (AI-Powered Diary) / Yapay Zeka Destekli Günlük

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter-brightgreen)
![Gemini AI](https://img.shields.io/badge/AI-Google_Gemini-orange)

## TR Türkçe 

DAiry, CustomTkinter ile tasarlanmış kullanıcı dostu bir arayüze sahip, notlarınızı güvenle sakladığınız ve içeriklerinize yapay zeka (Google Gemini) ile içgörülü analizler yapabilen yenilikçi bir günlük uygulamasıdır. Projedeki tüm şifreleme ve veritabanı yönetimleri güvenli bir şekilde `hash` algoritmaları kullanılarak yerel olarak sağlanır.

### Kullanılan Teknolojiler
- **Arayüz (UI):** CustomTkinter, Matplotlib
- **Veritabanı:** SQLite3, `hashlib` (Şifre kriptolama, PBKDF2 ile)
- **Yapay Zeka:** Google Gemini API (`google-genai`)
- **Diğer Bileşenler:** `python-dotenv` (Çevre değişkenleri yönetimi)

### Kurulum ve Çalıştırma
1. **Gereksinimleri Kurun:**  
   Proje dizininde terminali açarak gerekli kütüphaneleri yükleyin.
   ```bash
   pip install -r requirements.txt
   ```
2. **Ortam Değişkenlerini Ayarlayın:**  
   Ana dizinde ` .env ` adında bir dosya oluşturun ve içine Gemini API anahtarınızı ekleyin.
   ```env
   GEMINI_API_KEY=Sizin_API_Anahtarınız_Buraya
   ```
3. **Uygulamayı Başlatın:**
   ```bash
   python main.py
   ```

### Geliştirici Ekip
Bu proje **4 kişilik** bir takım tarafından modüler bir yaklaşımla geliştirilmiştir:
- **Enes & Mustafa:** Geliştirmenin temel ağırlığını yüklenerek projenin ana mimarisi, CustomTkinter UI entegrasyonu, modüllerin birleştirilmesi (Orchestration) ve genel yönetimi tamamladılar.
- **Tevfik:** Uygulamanın SQL tabanlı lokal veritabanı yönetimini (Veri kaydetme, tablolar ve şifre `hash`'leme güvenliği) yapılandırdı.
- **Halil:** Google Gemini (AI Engine) entegrasyonundan ve prompt mantığından sorumlu olarak yapay zeka analiz motorunu kurdu.

---

## EN English

DAiry is an innovative diary application with a user-friendly interface built with CustomTkinter. It allows you to securely store your notes and get insightful analysis using AI (Google Gemini). All password and database management tasks are safely handled locally using encryption hashing algorithms.

### Technologies Used
- **UI:** CustomTkinter, Matplotlib
- **Database:** SQLite3, `hashlib` (Password hashing via PBKDF2)
- **AI Engine:** Google Gemini API (`google-genai`)
- **Other Components:** `python-dotenv` (Environment variable management)

### Installation & Run
1. **Install Dependencies:**  
   Open your terminal in the target directory and run:
   ```bash
   pip install -r requirements.txt
   ```
2. **Setup Environment Variables:**  
   Create a `.env` file in the root directory and add your Gemini API key.
   ```env
   GEMINI_API_KEY=Your_API_Key_Here
   ```
3. **Launch the App:**
   ```bash
   python main.py
   ```

### The Development Team
This project was built by a **4-person** development team with a modular approach:
- **Enes & Mustafa:** Carried the primary weight of the project. They established the main architecture, orchestrated module integrations, built the CustomTkinter UI, and managed overall project structure.
- **Tevfik:** Handled all localized SQL database operations (Queries, tables, logging) and database security (`haslib` password hashing).
- **Halil:** Implemented the AI Engine by integrating the Google Gemini API and handling the prompt-engineering mechanics.

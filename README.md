# College AI Agent System

Sistem manajemen materi perkuliahan otomatis dengan integrasi Gemini AI dan Google Drive. Bisa diakses dari Laptop dan iPhone.

## Fitur Utama
- **Auto-Upload**: Upload file materi (PDF/DOCX/PPTX) dan sistem akan otomatis membuat folder di GDrive.
- **AI Mini Resume**: Otomatis membuat ringkasan materi menggunakan Gemini AI.
- **AI Discussion**: Chat dengan materi perkuliahan untuk bertanya hal-hal yang membingungkan.
- **Mobile Friendly**: Desain responsif yang nyaman digunakan di iPhone.

## Struktur GDrive
Sistem akan otomatis membuat struktur:
`KULIAH_UNSIA > [MATA_KULIAH] > [SESI_NAMA_MATERI_TANGGAL]`

## Cara Setup

### 1. Persiapan API
- **Gemini API**: Dapatkan API Key dari [Google AI Studio](https://aistudio.google.com/).
- **Google Drive API**:
  1. Buka [Google Cloud Console](https://console.cloud.google.com/).
  2. Buat Project baru.
  3. Enable "Google Drive API".
  4. Pergi ke "Credentials" > "Create Credentials" > "OAuth client ID".
  5. Pilih "Desktop app".
  6. Download JSON-nya dan simpan di folder `backend/` dengan nama `credentials.json`.

### 2. Konfigurasi Backend
1. Buka folder `backend/`.
2. Copy `.env.example` menjadi `.env`.
3. Isi `GEMINI_API_KEY` dengan key Anda.
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Jalankan Backend:
   ```bash
   python main.py
   ```
   *(Saat pertama kali dijalankan, akan muncul tab browser untuk login Google Drive)*.

### 3. Konfigurasi Frontend
1. Buka folder `frontend/`.
2. Install dependencies:
   ```bash
   npm install
   ```
3. Jalankan Frontend:
   ```bash
   npm run dev
   ```
4. Akses melalui Laptop: `http://localhost:5173`
5. Akses melalui iPhone: Cek IP Laptop Anda (misal `192.168.1.5`), lalu buka `http://192.168.1.5:5173` di Safari.

## Catatan Penting
- Pastikan Laptop dan iPhone berada di jaringan Wi-Fi yang sama.
- Untuk pertama kali upload, pastikan Anda mengizinkan akses Google Drive di browser Laptop.

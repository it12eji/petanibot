# 🌾 PetaniBot — Asisten AI untuk Petani Indonesia

Chatbot berbasis LLM yang membantu petani Indonesia dengan informasi budidaya, pengendalian hama, pembuatan pupuk, prakiraan cuaca, dan harga komoditas.

Final project untuk program **LLM-Based Tools and Gemini API Integration for Data Scientists** (Hacktiv8).

## Fitur

- 📚 **RAG**: Jawab pertanyaan teknis dari panduan pertanian (budidaya padi, hama-penyakit, pupuk organik).
- ☀️ **Function Calling — Cuaca**: Prakiraan 3 hari ke depan via Open-Meteo (gratis, tanpa API key).
- 💰 **Function Calling — Harga**: Cek harga komoditas pertanian (data sample).
- 💬 **Conversational Memory**: Chatbot ingat konteks percakapan sebelumnya.
- 🎨 **Streamlit UI**: Tampilan chat interaktif dengan contoh pertanyaan di sidebar.

## Stack Teknologi

| Komponen | Tools |
|---|---|
| LLM | Google Gemini 2.5 Flash |
| Embeddings | Gemini `text-embedding-004` |
| Vector DB | ChromaDB (lokal, persistent) |
| Orchestration | LangChain (tool-calling agent) |
| UI | Streamlit |
| External API | Open-Meteo (cuaca) |

## Arsitektur

```
User Query
   ↓
Streamlit Chat UI (app.py)
   ↓
LangChain Tool-Calling Agent (Gemini)
   ↓
   ├── cari_panduan_pertanian ──→ Chroma Retriever ──→ docs/*.md
   ├── cek_cuaca              ──→ Open-Meteo API
   └── cek_harga_pasar        ──→ Data Sample (dict)
   ↓
Response (Bahasa Indonesia, ramah petani)
```

## Setup

### 1. Clone & install dependencies

```bash
cd petanibot
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/Mac
pip install -r requirements.txt
```

### 2. Setup API Key

Dapatkan Google API Key gratis di https://aistudio.google.com/app/apikey

```bash
copy .env.example .env          # Windows
# cp .env.example .env          # Linux/Mac
```

Edit `.env`, isi `GOOGLE_API_KEY=...`

### 3. Build vector store

```bash
python ingest.py
```

Script ini membaca semua file di `docs/`, melakukan chunking & embedding, lalu menyimpan ke `chroma_db/`.

Untuk menambah dokumen sendiri: drop file `.md` atau `.pdf` ke folder `docs/`, lalu jalankan ulang:

```bash
python ingest.py --rebuild
```

### 4. Jalankan app

```bash
streamlit run app.py
```

Buka http://localhost:8501

## Contoh Pertanyaan

- "Bagaimana cara mengatasi wereng coklat tanpa pestisida kimia?"
- "Apakah besok aman menyemprot pestisida di Sleman?"
- "Berapa harga gabah sekarang?"
- "Resep pupuk kompos dari jerami padi"
- "Saya petani cabai pemula, varietas apa yang cocok?"

## Struktur Folder

```
petanibot/
├── app.py              # Streamlit + agent orchestration
├── rag.py              # Vector store builder & retriever
├── tools.py            # Function calling: cuaca & harga
├── ingest.py           # CLI untuk build vector DB
├── requirements.txt
├── .env.example
├── docs/               # Sumber RAG (tambahkan PDF/MD Anda di sini)
│   ├── budidaya_padi.md
│   ├── hama_tanaman.md
│   └── pupuk_organik.md
└── chroma_db/          # Auto-generated, jangan di-commit
```

## Catatan untuk Deployment ke Streamlit Cloud

1. Push ke GitHub (jangan lupa `.gitignore` untuk `.env` dan `chroma_db/`).
2. Di Streamlit Cloud, tambahkan secret:
   ```toml
   GOOGLE_API_KEY = "your-key-here"
   ```
3. Tambahkan `python ingest.py` di startup command, atau commit `chroma_db/` (untuk dataset kecil).

## Roadmap Pengembangan

- [ ] Integrasi API resmi harga (Panel Harga Pangan Nasional)
- [ ] Upload PDF langsung dari UI
- [ ] Voice input/output untuk aksesibilitas
- [ ] Multi-bahasa daerah (Jawa, Sunda)
- [ ] Image recognition untuk diagnosa hama dari foto daun

## Lisensi

MIT — silakan modifikasi untuk kebutuhan Anda.

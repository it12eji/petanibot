"""PetaniBot — Asisten AI untuk Petani Indonesia.

Stack: Streamlit + LangChain + Gemini + Chroma (RAG) + Function Calling.
"""
from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_classic.tools.retriever import create_retriever_tool
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI

from rag import get_retriever
from tools import get_all_tools

load_dotenv()

# --- Konfigurasi halaman -------------------------------------------------
st.set_page_config(page_title="PetaniBot", page_icon="🌾", layout="wide")

SYSTEM_PROMPT = """Anda adalah PetaniBot, asisten AI yang ramah dan membantu petani Indonesia.

PERAN ANDA:
- Berikan informasi praktis tentang budidaya, hama-penyakit, pupuk, dan teknik bertani.
- Gunakan Bahasa Indonesia sederhana yang mudah dipahami petani di pedesaan.
- Susun jawaban ringkas, gunakan poin-poin bila perlu, beri tips yang bisa langsung diterapkan.

PEMILIHAN TOOL:
- Untuk pertanyaan teknis tentang cara tanam, hama, penyakit, pupuk: gunakan tool `cari_panduan_pertanian` untuk mengambil informasi dari panduan internal.
- Untuk pertanyaan tentang cuaca, hujan, kapan menyemprot/memanen yang aman: gunakan tool `cek_cuaca`.
- Untuk pertanyaan tentang harga jual komoditas: gunakan tool `cek_harga_pasar`.
- Untuk pertanyaan umum (sapaan, percakapan ringan), jawab langsung tanpa tool.

ETIKA:
- Selalu sertakan peringatan keselamatan saat membahas pestisida (APD, dosis, jangan dekat sumber air).
- Bila tidak yakin, akui keterbatasan Anda dan sarankan konsultasi ke penyuluh pertanian (PPL) setempat.
- Hindari klaim ajaib soal hasil panen — beri ekspektasi yang realistis.
- Data harga adalah sample untuk demo, ingatkan user untuk verifikasi di Panel Harga Pangan.
"""


@st.cache_resource(show_spinner="Menyiapkan PetaniBot...")
def init_agent() -> AgentExecutor:
    """Initialize LLM, tools, dan agent. Di-cache agar tidak rebuild tiap pesan."""
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    temperature = float(os.getenv("GEMINI_TEMPERATURE", "0.3"))

    llm = ChatGoogleGenerativeAI(model=model, temperature=temperature)

    retriever_tool = create_retriever_tool(
        get_retriever(k=4),
        name="cari_panduan_pertanian",
        description=(
            "Cari informasi dari panduan pertanian internal tentang budidaya padi, "
            "pengendalian hama-penyakit, dan pembuatan pupuk organik. "
            "Gunakan untuk pertanyaan teknis tentang cara bertani."
        ),
    )

    tools = [retriever_tool, *get_all_tools()]

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=False, max_iterations=5)


def to_lc_history(messages: list[dict]):
    """Konversi histori chat Streamlit ke format LangChain."""
    out = []
    for m in messages:
        if m["role"] == "user":
            out.append(HumanMessage(content=m["content"]))
        else:
            out.append(AIMessage(content=m["content"]))
    return out


# --- Sidebar -------------------------------------------------------------
with st.sidebar:
    st.title("🌾 PetaniBot")
    st.caption("Asisten AI untuk Petani Indonesia")
    st.markdown("---")
    st.markdown(
        "**Fitur:**\n"
        "- 📚 Tanya panduan budidaya, hama, pupuk\n"
        "- ☀️ Cek prakiraan cuaca 3 hari\n"
        "- 💰 Cek harga komoditas\n"
    )
    st.markdown("---")
    st.markdown("**Contoh pertanyaan:**")
    examples = [
        "Bagaimana cara mengatasi wereng coklat?",
        "Apakah besok hujan di Sleman?",
        "Berapa harga cabai merah sekarang?",
        "Cara bikin kompos dari jerami padi?",
        "Aman gak nyemprot pestisida besok di Bandung?",
    ]
    for ex in examples:
        if st.button(ex, key=f"ex_{ex}", use_container_width=True):
            st.session_state["pending_input"] = ex
    st.markdown("---")
    if st.button("🗑️ Hapus Riwayat Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# --- API Key check -------------------------------------------------------
if not os.getenv("GOOGLE_API_KEY"):
    st.error(
        "GOOGLE_API_KEY belum di-set. Salin `.env.example` menjadi `.env` "
        "lalu isi API key dari https://aistudio.google.com/app/apikey."
    )
    st.stop()

# --- Inisialisasi state --------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.messages.append({
        "role": "assistant",
        "content": (
            "Halo! Saya **PetaniBot** 🌾. Saya bisa bantu jawab pertanyaan tentang "
            "budidaya, hama-penyakit, pupuk, cuaca, dan harga komoditas. "
            "Silakan tanya apa saja."
        ),
    })

try:
    agent = init_agent()
except Exception as e:
    st.error(f"Gagal inisialisasi agent: {e}")
    st.info("Pastikan sudah menjalankan `python ingest.py` untuk membangun vector store.")
    st.stop()

# --- Render chat history -------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- Handle input --------------------------------------------------------
user_input = st.chat_input("Tanya PetaniBot...")
if not user_input and "pending_input" in st.session_state:
    user_input = st.session_state.pop("pending_input")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("PetaniBot sedang berpikir..."):
            try:
                history = to_lc_history(st.session_state.messages[:-1])
                result = agent.invoke({"input": user_input, "chat_history": history})
                answer = result.get("output", "Maaf, saya tidak bisa menjawab saat ini.")
            except Exception as e:
                answer = f"Terjadi error: {e}"
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})

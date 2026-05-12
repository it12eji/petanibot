"""Smoke test PetaniBot - test tools, RAG, dan agent tanpa Streamlit."""
import sys
from dotenv import load_dotenv

load_dotenv()


def test_tools():
    print("\n=== TEST 1: Tools (Function Calling) ===")
    from tools import cek_cuaca, cek_harga_pasar

    print("\n[1a] cek_harga_pasar('cabai merah')")
    print(cek_harga_pasar.invoke({"komoditas": "cabai merah"}))

    print("\n[1b] cek_harga_pasar('singkong')  # tidak ada di sample")
    print(cek_harga_pasar.invoke({"komoditas": "singkong"}))

    print("\n[1c] cek_cuaca('Sleman')")
    print(cek_cuaca.invoke({"kota": "Sleman"}))


def test_rag():
    print("\n=== TEST 2: RAG Retriever ===")
    from rag import get_retriever
    retriever = get_retriever(k=3)
    docs = retriever.invoke("cara mengatasi wereng coklat")
    print(f"Retrieved {len(docs)} chunks")
    for i, d in enumerate(docs, 1):
        src = d.metadata.get("source", "?")
        preview = d.page_content[:150].replace("\n", " ")
        print(f"  [{i}] {src}: {preview}...")


def test_agent():
    print("\n=== TEST 3: Agent End-to-End ===")
    import os
    from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
    from langchain_classic.tools.retriever import create_retriever_tool
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_google_genai import ChatGoogleGenerativeAI
    from rag import get_retriever
    from tools import get_all_tools

    llm = ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        temperature=0.3,
    )
    retriever_tool = create_retriever_tool(
        get_retriever(k=4),
        name="cari_panduan_pertanian",
        description="Cari informasi panduan budidaya, hama, dan pupuk dari dokumen internal.",
    )
    tools = [retriever_tool, *get_all_tools()]
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Anda PetaniBot, asisten petani Indonesia. Gunakan tools yang sesuai. Jawab singkat dalam Bahasa Indonesia."),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
    ])
    agent = create_tool_calling_agent(llm, tools, prompt)
    executor = AgentExecutor(agent=agent, tools=tools, verbose=True, max_iterations=5)

    queries = [
        "Bagaimana cara mengatasi wereng coklat?",
        "Berapa harga gabah sekarang?",
        "Cuaca Bandung besok hujan tidak?",
    ]
    for q in queries:
        print(f"\n>>> USER: {q}")
        result = executor.invoke({"input": q, "chat_history": []})
        print(f"<<< BOT: {result['output']}")


if __name__ == "__main__":
    args = sys.argv[1:] or ["tools", "rag", "agent"]
    if "tools" in args:
        test_tools()
    if "rag" in args:
        test_rag()
    if "agent" in args:
        test_agent()
    print("\n[OK] Selesai")

import os
import re
import time
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

# ==========================================
# 1. 安全读取密钥 + 创建 DeepSeek 客户端
# ==========================================
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path, override=True)

API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not API_KEY:
    raise ValueError("❌ 没读到 DEEPSEEK_API_KEY，请检查 ai-lab/.env")

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.deepseek.com"
)

# ==========================================
# 2. 加载知识库并切块（复用任务 10）
# ==========================================
kb_dir = Path(__file__).resolve().parent / "kb_test"


def load_chunks(folder):
    chunks = []
    for file in sorted(folder.glob("*.txt")):
        text = file.read_text(encoding="utf-8")
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        if len(paragraphs) <= 1:
            paragraphs = [line.strip() for line in text.splitlines() if line.strip()]
        for para in paragraphs:
            chunks.append({
                "source": file.name,
                "text": para
            })
    return chunks

# ==========================================
# 3. 检索模块（复用任务 10 的双字词打分）
# ==========================================
STOP_BIGRAMS = {
    "什么", "为什", "怎么", "如何", "多少", "有多",
    "哪些", "哪里", "介绍", "一下", "请问", "是不", "不是"
}


def extract_bigrams(text):
    clean = "".join(ch for ch in text if '\u4e00' <= ch <= '\u9fff')
    return {clean[i:i + 2] for i in range(len(clean) - 1)}


def retrieve(question, chunks, top_k=2):
    q_bigrams = extract_bigrams(question) - STOP_BIGRAMS
    if not q_bigrams:
        return []

    df = {}
    chunk_bigrams = []
    for c in chunks:
        b = extract_bigrams(c["text"])
        chunk_bigrams.append(b)
        for gram in q_bigrams & b:
            df[gram] = df.get(gram, 0) + 1

    scores = []
    for c, b in zip(chunks, chunk_bigrams):
        matched = q_bigrams & b
        score = sum(1.0 / df.get(gram, 1) for gram in matched)
        if score > 0:
            scores.append((score, c))

    scores.sort(key=lambda x: x[0], reverse=True)
    return scores[:top_k]

# ==========================================
# 4. 流式调用 DeepSeek
# ==========================================
def ask_ai_stream(question, context):
    prompt = f"""请严格根据下面的【参考资料】回答问题。
如果资料里没有答案，请直接说“资料中没有相关信息”，不要编造。
回答尽量简洁，并在末尾注明用到了哪个来源文件。

【参考资料】
{context}

【问题】
{question}
"""

    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=[
            {"role": "system", "content": "你是一个严谨的知识库助手，只根据给定资料回答。"},
            {"role": "user", "content": prompt},
        ],
        stream=True
    )

    full_text = ""
    for chunk in response:
        if chunk.choices and chunk.choices[0].delta.content:
            piece = chunk.choices[0].delta.content
            full_text += piece
            print(piece, end="", flush=True)

    print()
    return full_text


# ==========================================
# 5. 写问答日志
# ==========================================
def save_log(question, answer, sources):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_path = Path(__file__).resolve().parent / "rag_chat_log.txt"

    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"[{now}] 问题：{question}\n")
        f.write(f"来源：{', '.join(sources)}\n")
        f.write(f"回答：{answer}\n")
        f.write("-" * 50 + "\n")


# ==========================================
# 6. 主循环：连续提问
#   while  循环，“q“退出
# ==========================================
def main():
    chunks = load_chunks(kb_dir)
    print(f"📚 已加载 {len(chunks)} 个知识片段。")
    print("输入问题开始提问；输入 q 退出。\n")

    while True:
        question = input("你问：").strip()

        if question.lower() == "q":
            print("👋 已退出知识库助手。")
            break

        if not question:
            print("⚠️ 问题不能为空，请重新输入。")
            continue

        t0 = time.time()
        top_chunks = retrieve(question, chunks, top_k=2)

        if not top_chunks:
            print("🤖：❌ 知识库里没有检索到相关内容。\n")
            continue

        sources = []
        context_parts = []

        print("\n🔍 命中片段：")
        for score, c in top_chunks:
            print(f"- [{c['source']}] (得分 {score:.2f})")
            if c["source"] not in sources:
                sources.append(c["source"])
            context_parts.append(f"[来源: {c['source']}]\n{c['text']}")

        context = "\n\n".join(context_parts)

        print("\n🤖：", end="", flush=True)
        answer = ask_ai_stream(question, context)

        save_log(question, answer, sources)
        print(f"⏱ 用时 {time.time() - t0:.1f} 秒，已写入 rag_chat_log.txt\n")


if __name__ == "__main__":
    main()


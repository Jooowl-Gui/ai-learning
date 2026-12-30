import os
import re
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# 1.安全读取 Key
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path,override=True)

API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not API_KEY:
    raise ValueError("❌ 没读到 DEEPSEEK_API_KEY")    

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.deepseek.com/"
    )

# 2.读取 kb_test 下所有的 txt 文件，按段落切分
kb_dir = Path(__file__).resolve().parent / "kb_test"

def load_chunks(folder):
    chunks = []
    for file in sorted(folder.glob("*.txt")):
        text = file.read_text(encoding="utf-8")
        # 优先按空行分段
        paragraphs = [p.strip()for p in re.split(r'\n\s*\n', text) if p.strip()]
        # 如果整个文件没有空行，就按行切分
        if len(paragraphs) <= 1:
            paragraphs = [line.strip() for line in text.splitlines() if line.strip()]
        for para in paragraphs:
            chunks.append({
                "source": file.name,
                "text": para
            })
    return chunks

chunks = load_chunks(kb_dir)
print(f"✅ 已加载 {len(chunks)} 个知识片段。")

# 3.极简检索：中文 2 字片段 + 稀有词权重
def extract_bigrams(text):
    clean = "".join(ch for ch in text if '\u4e00' <= ch <= '\u9fff')
    return {clean[i:i + 2] for i in range(len(clean)-1)}

STOP_BIGRAMS = {
   "什么", "为什", "怎么", "如何", "多少", "有多",
    "哪些", "哪里", "介绍", "一下", "请问", "是不", "不是"
}

def retrieve(question,top_k = 2):
    q_bigrams = extract_bigrams(question) - STOP_BIGRAMS
    if not q_bigrams:
        return []

    # 统计每个片段出现在几个块里，越常见权重月底
    df = {}
    chunk_bigrams = []
    for c in chunks:
        b =extract_bigrams(c["text"])
        chunk_bigrams.append(b)
        for gram in q_bigrams & b : 
            df[gram] = df.get(gram,0) + 1

    scores = []
    for c,b in zip(chunks,chunk_bigrams):
        matched = q_bigrams & b
        score = sum(1.0 / df.get(gram,1) for gram in matched)
        if score > 0:
            scores.append((score,c))

    scores.sort(key=lambda x:x[0],reverse=True)
    return scores[:top_k]

# 4.问题与检索
question = input("请输入你的问题：").strip()
top_chunks = retrieve(question,top_k=2)

if not top_chunks:
    print("❌ 知识库里没有检索到相关内容。")
else:
    print("\n🔍 检索到的 TOP 知识块：")
    context_parts = []

    for score, c in top_chunks:
        print(f"- [{c['source']} ](得分 {score:.2f}){c['text']}")
        context_parts.append(f"[来源: {c['source']}]\n{c['text']}")

    context = "\n\n".join(context_parts)

    prompt = f"""请严格根据下面的【参考资料】回答问题。
    如果资料里没有答案，请直接说“资料中没有相关信息”，不要编造。

【参考资料】
{context}

【问题】
{question}
"""

    response = client.chat.completions.create(
        model = "deepseek-flash",
        messages = [
            {"role": "system", "content": "你是一个严谨的知识库助手，只根据给定资料回答。"},
            {"role": "user", "content": prompt},
        ],
        stream = False
    )
    print("\n🤖 回答：")
    print(response.choices[0].message.content)


    


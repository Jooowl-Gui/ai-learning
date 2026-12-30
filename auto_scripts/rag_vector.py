import os
import re
import math
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# 1. 安全读取 Key
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path, override=True)

API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not API_KEY:
    raise ValueError("❌ 没读到 DEEPSEEK_API_KEY")

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.deepseek.com"
)

# 2. 加载知识块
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


# 3. 把文本变成“词频向量”（这里用双字词当特征）
def text_to_vector(text):
    clean = "".join(ch for ch in text if '\u4e00' <= ch <= '\u9fff')
    vector = {}
    for i in range(len(clean) - 1):
        gram = clean[i:i + 2]
        vector[gram] = vector.get(gram, 0) + 1
    return vector

# 4. 计算余弦相似度
def cosine_similarity(v1,v2):
    # 分子：同名字段乘积之和（点积）
    dot = 0.0
    for key in v1:
        if key in v2:
            dot += v1[key] * v2[key]

    # 分母：两个向量长度相乘
    len1 = math.sqrt(sum(x * x for x in v1.values()))
    len2 = math.sqrt(sum(x * x for x in v2.values()))

    if len1 == 0 or len2 == 0:
        return 0.0  

    return dot / (len1 * len2)

def retrieve(question, chunks, top_k=2):
    q_vec = text_to_vector(question)
    scored = []

    for c in chunks:
        c_vec = text_to_vector(c["text"])
        score = cosine_similarity(q_vec, c_vec)
        if score > 0:
            scored.append((score, c))

    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:top_k]   


# 5. 提问与生成
chunks = load_chunks(kb_dir)
print(f"✅ 已加载 {len(chunks)} 个知识片段。")

question = input("请输入你的问题：").strip()
top_chunks = retrieve(question, chunks, top_k=2)

if not top_chunks:
    print("❌ 知识库里没有检索到相关内容。")
else:
    print("\n🔍 检索到的 TOP 知识块：")
    context_parts = []

    for score, c in top_chunks:
        print(f"- [{c['source']}](得分 {score:.3f}){c['text']}")
        context_parts.append(f"[来源: {c['source']}]\n{c['text']}")

    context = "\n".join(context_parts)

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
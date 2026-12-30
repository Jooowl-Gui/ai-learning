import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# 1. 安全读取 ai-lab/.env 里的 Key
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path, override=True)

API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not API_KEY:
    raise ValueError("❌ 没读到 DEEPSEEK_API_KEY")

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.deepseek.com"
)

# 2. 读取知识库文件，按行切分
note_path = Path(__file__).resolve().parent / "kb_test" / "shenzhen_note.txt"
lines = note_path.read_text(encoding="utf-8").splitlines()

def retrieve(question):
    """极简检索：把问题拆成汉字集合，和每一行比较重合度"""
    q_chars = {ch for ch in question if '\u4e00' <= '\u9fff'}
    matched = []

    for line in lines:
        line_chars = {ch for ch in line if '\u4e00' <= '\u9fff'}
        overlap = q_chars & line_chars

    # 重合 2 个及以上汉字就认为相关

        if len(overlap) >= 2:
            matched.append(line)

    return matched

# 3. 接收问题
question = input("请输入你的问题：").strip()

# 4.先检索
related_lines = retrieve(question)

if not related_lines:
    print("❌ 知识库里没有检索到相关内容。")

else:
    context = "\n".join(related_lines)

    print("\n🔍 检索到的资料片段：")
    print(context)

    # 5. 只把检索到的片段 + 问题发给 AI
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



import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# 1. 安全读取 ai-lab/.env 里的 Key
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path, override=True)

API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not API_KEY:
    raise ValueError("❌ 没读到 DEEPSEEK_API_KEY")

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.deepseek.com"
)

# 2. 读取知识库文件，按行切分
note_path = Path(__file__).resolve().parent / "kb_test" / "shenzhen_note.txt"
lines = note_path.read_text(encoding="utf-8").splitlines()


def retrieve(question):
    """极简检索：把问题拆成汉字集合，和每一行比较重合度"""
    q_chars = {ch for ch in question if '\u4e00' <= ch <= '\u9fff'}
    matched = []

    for line in lines:
        line_chars = {ch for ch in line if '\u4e00' <= ch <= '\u9fff'}
        overlap = q_chars & line_chars

        # 重合 2 个及以上汉字就认为相关
        if len(overlap) >= 2:
            matched.append(line)

    return matched


# 3. 接收问题
question = input("请输入你的问题：").strip()

# 4. 先检索
related_lines = retrieve(question)

if not related_lines:
    print("❌ 知识库里没有检索到相关内容。")
else:
    context = "\n".join(related_lines)

    print("\n🔍 检索到的资料片段：")
    print(context)

    # 5. 只把检索到的片段 + 问题发给 AI
    prompt = f"""请严格根据下面的【参考资料】回答问题。
如果资料里没有答案，请直接说“资料中没有相关信息”，不要编造。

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
        stream=False
    )

    print("\n🤖 回答：")
    print(response.choices[0].message.content)
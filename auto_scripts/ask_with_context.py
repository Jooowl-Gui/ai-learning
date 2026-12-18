import os 
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# 1. 安全读取密钥（沿用之前的方式）

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path,override=True)

API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not API_KEY:
    raise ValueError("❌ 没读到 DEEPSEEK_API_KEY")

client = OpenAI(
    api_key = API_KEY,
    base_url = "https://api.deepseek.com"
)

# 2. 读取本地资料
note_path = Path(__file__).resolve().parent / "kb_test" / "shenzhen_note.txt"
context = note_path.read_text(encoding="utf-8")

# 3. 接收用户问题

question = input("请输入你的问题：").strip()

# 4. 把资料和问题一起并进 Prompt
prompt = f"""请严格根据下面的【参考资料】回答问题。
如果资料里没有答案，请直接说“资料中没有相关信息"，不要编造。

【参考资料】
{context}

【问题】
{question}
"""

# 5. 调 deepseek
response = client.chat.completions.create(
    model = "deepseek-flash",
    messages = [
        {"role":"system","content":"你是一个严谨的知识库助手，只根据给定资料回答。"},
        {"role": "user", "content": prompt},
    ] 
)

print("\n 回答")
print(response.choices[0].message.content)



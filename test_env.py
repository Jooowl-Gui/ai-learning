import os
from dotenv import load_dotenv

# 加载当前目录及上级目录中的 .env
load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")

if api_key:
    print("✅ 成功读取到 API Key")
    print(f"前缀：{api_key[:6]}...，长度：{len(api_key)}")
else:
    print("❌ 没有读到 DEEPSEEK_API_KEY，请检查 .env 是否存在")
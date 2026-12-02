from openai import OpenAI

# 替换成你自己的 API Key
API_KEY = "sk-c0cf7e6a7fbe4b8887d5dae452018119"

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.deepseek.com",  # DeepSeek 的接口地址
)

response = client.chat.completions.create(
    model="deepseek-flash",  # 使用 Flash 模型，便宜且够用
    messages=[
        {"role": "user", "content": "你好，请介绍你自己"}
    ],
    stream=False,
)

print(response.choices[0].message.content)
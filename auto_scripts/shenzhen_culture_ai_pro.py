import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# ==========================================
# 1. 安全读取 ai-lab/.env 里的 DeepSeek Key
# ==========================================

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not API_KEY:
    raise ValueError("❌ 没读到 DEEPSEEK_API_KEY，请检查 ai-lab/.env 文件")

client = OpenAI(
    api_key = API_KEY,
    base_url="https://api.deepseek.com"
)


# ==========================================
# 2. 数据层：只保留名字和标签，深度讲解交给 AI
# ==========================================

shenzhen_spots = {
    "1": {
        "name": "南头古城",
        "tag": "1700多年历史 · 深港之根",
    },
    "2": {
        "name": "大鹏所城",
        "tag": "明代海防军事堡垒",
    },
    "3": {
        "name": "蛇口与改革开放印记",
        "tag": "现代深圳的起点",
    },
    "4": {
        "name": "客家围屋与本土村落",
        "tag": "移民文化与宗族记忆",
    },
}

# 可选缓存：同一个编号只调用一次 AI，避免重复花钱
ai_cache = { }

# ==========================================
# 3. 展示层：菜单逻辑不变
# ==========================================
def show_menu():
    print("\n📚 深圳历史文化深度查询")
    print("-" * 30)
    for key, spot in shenzhen_spots.items():
        print(f"{key}. {spot['name']}（{spot['tag']}）")
    print("0. 退出")

# ==========================================
# 4. 查询层：固定 depth 换成 DeepSeek 生成
# ==========================================

def ask_ai_depth(spot_name):
    prompt =(
          f"请用 150 到 250 字中文，介绍深圳的「{spot_name}」的历史文化深度。"
        "要求：讲清楚它的历史背景、文化意义，以及它为什么能代表深圳。"
        "语言通俗但有信息量，不要分点，直接成段。"
    )

    response = client.chat.completions.create(
        model = "deepseek-flash",
        messages = [
            {
                "role" : "system",
                "content" : "你是一个熟悉深圳历史文化的研究员，回答准确、简洁、有深度。"
            },
            {"role" : "user","content" : prompt}
        ],
        stream = True  # ✅ 改成 True
    )

    full_text = ""
    for chunk in response: # 流式要循环每个小块
        if chunk.choices and chunk.choices[0].delta.content:
            piece = chunk.choices[0].delta.content
            full_text += piece
            print(piece,end = "",flush = True) # 一个字一个字打印

    print() # 最后换行
    return full_text

  

def show_detail(choice):
    spot = shenzhen_spots.get(choice)
    if not spot:
        print("❌ 没有这个编号，请重新输入。")
        return

    name = spot["name"]
    print(f"\n {name}")
    print(f"标签： {spot['tag']}")

    # 如果之前查过，直接用缓存
    if choice in ai_cache:
        print(f"深度简介：{ai_cache[choice]}")
        return

    print(" 正在请 DeepSeek 生成深度讲解，请稍等...\n深度简介：", end="", flush=True)
    
    try:
        depth = ask_ai_depth(name)
        ai_cache[choice] = depth
        print(f"深度简介：{depth}")
    except Exception as e:
        print(f"\n❌ 调用 AI 失败：{e}")


# ==========================================
# 5. 主循环：交互逻辑完全不变
# ==========================================
while True:
    show_menu()
    user_choice = input("\n请输入编号：").strip()

    if user_choice == "0":
        print("👋 已退出，下次再来了解深圳。")
        break

    show_detail(user_choice)

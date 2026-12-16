import os
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI


# ==========================================
# 1. 安全读取 ai-lab/.env 里的 DeepSeek Key
# ==========================================

env_path = Path(__file__).resolve().parent.parent / ".env"  # ✅ 大写 Path
load_dotenv(env_path)

API_key = os.getenv("DEEPSEEK_API_KEY")

if not API_key:
    raise ValueError("❌ 没读到 DEEPSEEK_API_KEY，请检查 ai-lab/.env 文件")

client = OpenAI(
    api_key = API_key,
    base_url= "https://api.deepseek.com"  
)


# ==========================================
# 2. 数据层与缓存
# ==========================================

shenzhen_spots = {
    "1":{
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

ai_cache = {}


# ==========================================
# 3. 展示菜单
# ==========================================

def show_menu():
    print("\n📚 深圳历史文化深度查询")
    print("-" * 40)
    for key, spot in shenzhen_spots.items():
        print(f"{key}.{spot['name']} ({spot['tag']})")
    print("0. 退出")
    print("提示：可直接输入编号，也可输入景点名称（如：南头 / 大鹏所城）")

# ==========================================
# 4. 输入解析：编号或名字 -> 标准编号
# ==========================================

def resolve_choice(user_input):
    if not user_input:
        return None

    # 分支1: 直接输入编号
    if user_input in shenzhen_spots:
        return user_input

    # 分支2: 输入完整名称或部分名称
    for key,spot in shenzhen_spots.items():
        if user_input == spot["name"] or user_input in spot["name"]:
            return key

    return None

# ==========================================
# 5. 日志层：追加写入本地 txt
# ==========================================

def save_to_log(name,content):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_path = Path(__file__).resolve().parent / "shenzhenculture_ai.txt"  # ✅ P 必须大写

    with open(log_path,"a",encoding="utf-8") as f:
        f.write(f"[{now}] {name}\n")
        f.write(f"{content}\n")
        f.write("-"*40 + "\n")

# ==========================================
# 6. AI 生成层：流式调用 DeepSeek
# ==========================================

def ask_ai_depth(spot_name):
    prompt = (
        f"请用 150 到 250 字中文，介绍深圳的「{spot_name}」的历史文化深度。"
        "要求：讲清楚它的历史背景、文化意义，以及它为什么能代表深圳。"
        "语言通俗但有信息量，不要分点，直接成段。"
    )

    response = client.chat.completions.create(
        model = "deepseek-flash",  # 如果提示模型不存在，改成 deepseek-chat
        messages =[{
            "role" : "system",
            "content" : "你是一个熟悉深圳历史文化的研究员，回答准确、简洁、有深度。"
        },
        {"role":"user","content":prompt},
        ],
        stream = True
    )

    full_text = ""

    for chunk in response:
        # 流式块里文字在 delta.content 中，且可能为空
        if chunk.choices and chunk.choices[0].delta.content:
            piece = chunk.choices[0].delta.content
            full_text += piece
            print(piece,end = "",flush = True)

    print()
    return full_text

# ==========================================
# 7. 查询协调层
# ==========================================

def show_detail(choice):
    spot = shenzhen_spots.get(choice)
    if not spot:
        print("❌ 没有这个编号，请重新输入。")
        return

    name = spot["name"]
    print(f"\n {name}")
    print(f"标签:{spot['tag']}")

    # 缓存命中直接输出
    if choice in ai_cache:
        print(f"深度简介:{ai_cache[choice]}")
        return

    print("🤖 正在请 DeepSeek 生成深度讲解，请稍等...\n深度简介:", end="", flush=True)

    try:
        depth = ask_ai_depth(name)
        ai_cache[choice] = depth
    except Exception as e:
        print(f"\n❌ 调用 AI 失败：{e}")
        return

    try:
        save_to_log(name, depth)
    except Exception as e:
        print(f"\n⚠️ 写日志失败：{e}")


    

# ==========================================
# 8. 主循环
# ==========================================

while True:
    show_menu()
    user_input = input("\n请输入编号或景点名称:").strip()

    if user_input == "0":
        print("👋 已退出，下次再来了解深圳。")
        break

    choice = resolve_choice(user_input)

    if choice is None:
        print("❌ 没有找到对应的编号或景点名称，请重新输入。")
        continue

    show_detail(choice)


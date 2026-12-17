import os
from datetime import datetime

# 1.获取今天的日期，格式：年-月-日
today = datetime.now().strftime("%Y-%m-%d")

# 2. 确保存放日记的文件夹存在（不存在就建，存在也不报错）
folder = "My_diaries"
os.makedirs(folder,exist_ok=True)

# 3.拼出今天的日记文件路径，比如 My_diaries/2026-12-14.txt
file_path = os.path.join(folder,f"{today}.txt")

 # 4.接受用户输入 
# content = input("今天学到了什么？写一句吧：\n")

# # 5. 用追加模式写入，防止同一天写多次被覆盖
# with open(file_path,"a",encoding="utf-8") as f:
#     f.write(f"-{content}\n")

# print (f"\n✅ 已保存到：{file_path}")

with open(file_path,"a",encoding="utf-8") as f:
    for i in range(3):
        content = input(f"第{i + 1} 条学到了什么？\n" )
        f.write(f"-{content}\n ")
        print("已记录 ✅\n")

print(f"✅ 今天 3 条记录已全部保存到：{file_path}")


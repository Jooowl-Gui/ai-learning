import os

def search_in_notes(folder,keyword):
    # 1. 检查文件是否存在
    if not os.path.exists(folder):
        print(f"❌ 找不到文件夹：{folder}")
        return

    found_count = 0     # 记录找到多少处
    files = os.listdir(folder)

    # 2.外层循环：挨个查看文件夹里的文件
    for filename in files:
        if filename.endswith(".txt"):
            file_path = os.path.join(folder,filename)

            # 3.打开文件，逐行阅读
            with open(file_path,"r",encoding="utf-8") as f:
                line_number = 1 
                for line in f:
                    # 4.判断关键词是否在这一行里
                    if keyword in line:
                        print(f" {filename } 第 {line_number} 行 :{line.strip()}")
                        found_count += 1
                    line_number += 1

    # 5.统计结果
    if found_count == 0:
        print(f"没有找到包含 「{keyword}」的内容。")
    else:
        print(f"\n 共找到 {found_count} 处匹配")


# =================================
# 启动
# =================================

user_keyword = input ("请输入要搜索的关键词：")
search_in_notes("notes_test",user_keyword)
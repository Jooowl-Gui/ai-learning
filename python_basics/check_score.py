# 1.定义函数，括号里留1 个参数（坑位）
def check_score(name,score):
    # 注意：这里的 score 只是个代名词 ，谁被塞劲来，它就代表谁
    if score    >= 60:
        print(f"{name},分数是{score},恭喜你，及格了！")
    else:
        print(f"{name},分数是{score},很遗憾，您没有及格。")



# ----
# 2.调用函数：把真实的分数填入参数里

check_score("李阳",85)
check_score("刘三儿",90)
check_score("王朔",59)


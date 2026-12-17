
# 深圳历史文化数据：用嵌套字典存信息

shenzhen_spots = {
    "1":{
        "name" : "南头古城",
        "tag" : "1700多年历史 · 深港之根",
        "depth":  ("南头古城是深圳、香港历史文化的源头之一，自东晋设郡以来就是岭南沿海的行政与海防重地。"
            "城内保留着城门、古街和广府民居，见证了从古代海防到近代墟市、再到现代城市化的层叠历史。"
            )
    },
    "2": {
        "name" : "大鹏所城",
        "tag" : "明代海防军事堡垒",
        "depth" : (
             "大鹏所城建于明洪武年间，是明清两代抗击倭寇、守护海疆的重要军事要塞。"
             "城内将军府、古民居和青石板路保存较好，是深圳“鹏城”别称的重要历史来源之一，也体现了移民与海防文化。"
        )
    },
    "3" : {
        "name" : "蛇口与改革开放印记",
        "tag" : "现代深圳的起点",
        "depth" : (
            "深圳原住民中有大量客家人，围屋、祠堂和村落布局体现了宗族聚居、防御与迁徙文化。"
            "这些空间与后来的移民城市气质叠合，构成深圳“多元移民文化”的底层脉络。"
        )
    },
     "4": {
        "name": "客家围屋与本土村落",
        "tag": "移民文化与宗族记忆",
        "depth": "深圳原住民中有大量客家人，围屋、祠堂和村落布局体现了宗族聚居、防御与迁徙文化。"
    }
}


def show_menu():
    print("\n 深圳历史文化深度查询")
    print("-"*30)

    for key,spot in shenzhen_spots.items():
        print(f"{key}.{spot['name']}({spot['tag']})")
    print("0. 退出")  # 只打印一次

def show_detail(choice):
    spot = shenzhen_spots.get(choice)
    if not spot:
        print(" 没有这个编号，请重新输入。")
        return
    print(f"\n {spot['name']}")
    print(f"标签: {spot['tag']}")
    print(f"深度简介：{spot['depth']}")

#  主循环：反复查询，直到输入 0
while True:
    show_menu()
    user_choice = input("\n 请输入编号：").strip()

    if user_choice == "0":
        print("已退出，下次再来了解深圳。")
        break

    show_detail(user_choice)

    input("\n按回车继续……") # 暂停一下，让输出更像一问一答
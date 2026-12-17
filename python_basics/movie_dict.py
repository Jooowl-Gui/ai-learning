# 1.创建一个包含 5 部电影的字典（电影名：评分）
my_movies = {
    "星际穿越": 9.4,
    "盗梦空间": 9.3,
    "流浪地球": 8.5,
    "复仇者联盟": 8.2,
    "阿凡达": 8.8   
}

# 2.用 for 循环打印出来

# print("我最喜欢的5部电影：")

# movie_name 是键，score 是值，.items() 负责把它们一对一对拿出来

# for movie_name,score in my_movies.items():
#    print(f"电影：{movie_name},评分：{score}")

# 3.循环 + 判断

for movie_name,score in my_movies.items():
    # 如果评分大于 9.0 
    if score > 9.0:
        print (f"电影：{movie_name},评分：{score}-—— ✨（神作！）")
    # 否则（评分小于等于 9.0）
    else:
        print(f"电影：{movie_name},评分：{score}")



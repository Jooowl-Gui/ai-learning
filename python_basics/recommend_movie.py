# 定义一个函数，它接收一个字典
def recommend_movie(movie_dict):
    print("📺 为您生成今日推荐：")

    for name,score in movie_dict.items():
        if score > 9.0:
            print(f"👉 强烈推荐神作：{name}")
        else:
            print(f"👉 可以看看：{name}")

# 准备数据
my_movies = {"星际穿越": 9.4, "流浪地球": 8.5}

# 调用函数，把字典喂给它

recommend_movie(my_movies)

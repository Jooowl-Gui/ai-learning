def make_juice(fruit,sugar):
    #假设每份水果出 200ml 果汁，每克糖增加 10ml 体积
    volume = 200 + (sugar*10)
    return volume # 把计算好的体积交出来

# 把函数返回的结果，装进一个叫 my_drink 的变量里
my_drink = make_juice("apple",5)

print(f"I get a cup of {my_drink} ml juice!")


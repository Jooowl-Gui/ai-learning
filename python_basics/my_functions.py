def calculate_area(length,width):
    # 计算面积
    area = length * width
    # 把结果交出来（返回）
    return area

my_length = 10 
my_width = 5

# 把参数喂给函数，并把 return出来的结果装进 result 变量里
result = calculate_area(my_length,my_width)

# 打印结果

print(f"长为{my_length},款为{my_width}的矩形面积为: {result}")
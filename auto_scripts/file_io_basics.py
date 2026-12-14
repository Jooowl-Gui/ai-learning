# 1. 写文件：创建一个名为 note.txt 的文件，并写入内容
with open("note.txt","w",encoding="utf-8") as f:
    f.write("你好，这是我用 Python 自动生成的第一行字！\n")
    f.write("写文件其实就像往记事本里记东西一样简单。\n")

print("✅ note.txt 写入完成！")


# 2.读文件：把刚才写进去的内容再读出来看看

with open("note.txt","a",encoding="utf-8") as f:
    content = f.write("你已经找到点编写的感觉了哈。\n")

print("/n 📖 读出来的内容是：")
print(content)


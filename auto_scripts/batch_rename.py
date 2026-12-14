import os 

def batch_rename(folder,prefix):
    # 1.检查文件夹是否存在
    if not os.path.exists(folder):
        print(f"❌ 找不到文件夹：{folder}")
        return

    # 2.拿到文件夹里的所有文件名
    files = os.listdir(folder)

    # 3. 准备一个计数器，从1开始编号
    count = 1

    # 4.挨个检查文件
    for filename in files:
        # 只处理一 .txt 结尾的文件
        if  filename.endswith(".txt"):
            old_path = os.path.join(folder ,filename)

            # 生成新名字，：02d 表示数字补足两位，比如 1 ->  01
            new_filename = f"{prefix}_{count:02d}.txt"
            new_path = os.path.join(folder,new_filename)

            # 执行命令
            os.rename(old_path,new_path)
            print(f"✅ {filename}  ->  {new_filename}")

            # 编号加 1 
            count += 1 

    print ("\n🎉 批量重命名完成！")


batch_rename("rename_test","笔记")

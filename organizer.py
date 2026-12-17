import os
import shutil

# 1. 设置要整理的文件夹名称（和这个脚本在同一个目录下）
target_folder = "Downloads_Test"

# 检查这个文件夹是否存在
if not os.path.exists(target_folder):
    print(f"找不到名为 {target_folder} 的文件夹，请先在左侧新建一个！")
else:
    # 2. 定义分类规则（字典格式：后缀名 -> 文件夹名）
    file_rules = {
        ".jpg": "Images",
        ".png": "Images",
        ".html":"Webs",
        ".docx":"Documents",
        ".pdf": "PDFs",
        ".webp":"Images"
    }

    # 3. 遍历目标文件夹里的所有内容
    for filename in os.listdir(target_folder):
        # 获取文件的完整路径
        file_path = os.path.join(target_folder, filename)

        # 如果是文件夹，就跳过，不处理
        if os.path.isdir(file_path):
            continue

        # 提取文件的后缀名，并转换成小写（防止 .JPG 识别不了）
        # os.path.splitext 会把 "test.txt" 拆成 ("test", ".txt")
        ext = os.path.splitext(filename)[1].lower()

        # 4. 如果后缀名在我们的规则里
        if ext in file_rules:
            # 获取对应要放进去的文件夹名（比如 "Images"）
            folder_name = file_rules[ext]
            # 拼出这个分类文件夹的完整路径
            folder_path = os.path.join(target_folder, folder_name)

            # 如果分类文件夹不存在，就自动创建它
            if not os.path.exists(folder_path):
                os.makedirs(folder_path)
                print(f"创建了新文件夹：{folder_name}")

            # 5. 处理同名文件覆盖问题
            dest_path = os.path.join(folder_path, filename)
            if os.path.exists(dest_path):
                # 如果重名，就拆开名字，加个数字后缀，比如 test(1).txt
                base_name, extension = os.path.splitext(filename)
                counter = 1
                while os.path.exists(dest_path):
                    new_filename = f"{base_name}({counter}){extension}"
                    dest_path = os.path.join(folder_path, new_filename)
                    counter += 1

            # 6. 真正执行移动操作
            shutil.move(file_path, dest_path)
            print(f"成功移动：{filename} -> {folder_name}/")

    print("\n✨ 整理完成！去文件夹里看看吧。")
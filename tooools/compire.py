# # 设置两个输入文件和输出文件的路径
# file1 = "/sda/Datasets/file_names4.txt"  # 第一个文件
# file2 = "/sda/Datasets/file_names3.txt"  # 第二个文件
# output_file = "/sda/Datasets/unique_files.txt"  # 输出文件，存储不重复的文件名
#
# # 读取两个文件的内容
# with open(file1, "r") as f1:
#     files1 = set(line.strip() for line in f1)
#
# with open(file2, "r") as f2:
#     files2 = set(line.strip() for line in f2)
#
# # 找出两个文件中不重复的文件名
# unique_files = files1.symmetric_difference(files2)
#
# # 将不重复的文件名写入输出文件
# with open(output_file, "w") as f_out:
#     for file in unique_files:
#         f_out.write(file + "\n")
#
# print(f"不重复的文件名已保存到 {output_file}")
import os

# 设置目标文件夹和存有文件名的txt文件
folder_path = "/sda/Datasets/val"  # 替换为实际的文件夹路径
txt_file = "/sda/Datasets/file_names3.txt"  # 替换为包含文件名的txt文件路径

# 读取txt文件中的文件名
with open(txt_file, "r", encoding="utf-8") as f:
    filenames_to_delete = {line.strip() for line in f}  # 读取文件名并去除换行符

# 遍历文件夹，删除匹配的文件
for filename in os.listdir(folder_path):
    name,ext = os.path.splitext(filename)
    file_path = os.path.join(folder_path, filename)
    if name in filenames_to_delete and os.path.isfile(file_path):
        os.remove(file_path)
        print(f"Deleted: {filename}")

print("删除完成！")

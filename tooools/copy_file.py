#随机拷贝200个文件夹到另一个目录
import os
import shutil
import random

# 源文件夹路径和目标文件夹路径
source_dir = "/mnt/sda/Datasets/配电总数据集/images_copy_zhu/images_homo"   # 替换为你的源文件夹路径
target_dir = "/mnt/sda/zhushihao/learning/tooools/test_dedup"   # 替换为你的目标文件夹路径
num_folders = 200

# 获取所有子文件夹（只包含一级子文件夹）
all_folders = [f for f in os.listdir(source_dir) if os.path.isdir(os.path.join(source_dir, f))]

# 随机抽取200个
selected_folders = random.sample(all_folders, min(num_folders, len(all_folders)))

# 确保目标文件夹存在
os.makedirs(target_dir, exist_ok=True)

# 复制文件夹
for folder in selected_folders:
    src_path = os.path.join(source_dir, folder)
    dst_path = os.path.join(target_dir, folder)
    shutil.copytree(src_path, dst_path)

print(f"已随机复制 {len(selected_folders)} 个文件夹到 {target_dir}")

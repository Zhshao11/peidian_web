import os
import shutil
from tqdm import tqdm

src_root = '/sda/zhushihao/outputs/dedup_outputs(copy)'     # 原始文件夹路径
dst_root = '/sda/zhushihao/outputs/dedup_before'   # 想统一存放所有文件的文件夹

# 创建目标文件夹（如果不存在）
os.makedirs(dst_root, exist_ok=True)

# 遍历所有子目录中的文件
for root, dirs, files in tqdm(os.walk(src_root), desc='Copying files'):
    for file in files:
        src_path = os.path.join(root, file)
        dst_path = os.path.join(dst_root, file)

        # 如果文件名重复，可以加上子目录信息或序号来避免覆盖
        if os.path.exists(dst_path):
            base, ext = os.path.splitext(file)
            i = 1
            while os.path.exists(dst_path):
                dst_path = os.path.join(dst_root, f"{base}_{i}{ext}")
                i += 1

        shutil.copy(src_path, dst_path)
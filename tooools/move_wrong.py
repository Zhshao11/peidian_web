import os
import re
import shutil
import pandas as pd

def extract_id(filename):
    """提取文件名前的数字"""
    # 如果有括号，取左括号前的数字
    match = re.match(r"(\d+)\s*\(", filename)
    if match:
        return match.group(1)
    # 否则直接提取文件名中的数字
    match = re.search(r"(\d+)", filename)
    if match:
        return match.group(1)
    return None

def copy_files_from_excel(excel_path, root_path, save_path):
    # 读取Excel
    df = pd.read_excel(excel_path)

    if not os.path.exists(save_path):
        os.makedirs(save_path)

    for _, row in df.iterrows():
        filename = str(row["来源图片"])
        num_id = extract_id(filename)
        if num_id is None:
            print(f"❌ 无法提取数字ID: {filename}")
            continue

        # 源文件路径
        src_file = os.path.join(root_path, num_id, filename)
        src_img = src_file + ".JPG"
        src_json = src_file + ".json"

        # 目标路径
        dst_file = os.path.join(save_path, os.path.basename(src_img))
        dst_json = os.path.join(save_path, os.path.basename(src_json))

        # 复制文件
        if os.path.exists(src_img):
            shutil.copy(src_img, dst_file)
            print(f"✅ 复制成功: {src_img} -> {dst_file}")
        else:
            print(f"❌ 文件不存在: {src_file}")

        if os.path.exists(src_json):
            shutil.copy(src_json, dst_json)
            print(f"✅ 复制成功: {src_json} -> {dst_json}")
        else:
            print(f"❌ JSON不存在: {src_json}")

if __name__ == "__main__":
    excel_path = "/mnt/sda/zhushihao/learning/tooools/dedup_excel/设备编号汇总最终结果420/错误统计汇总.xlsx"   # 你的Excel文件路径
    root_path = "/mnt/sda/zhushihao/learning/tooools/dedup/dedup_420_random_images"  # 根目录
    save_path = "/mnt/sda/zhushihao/learning/tooools/dedup/dedup_420_save_wrong"  # 保存目录
    copy_files_from_excel(excel_path, root_path, save_path)

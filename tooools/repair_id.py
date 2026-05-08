import os
import json
import pandas as pd
import re
# === 需要配置的路径 ===
         # JSON 文件夹

import json
import os
import re

def extract_chinese(s: str) -> str:
    """提取字符串中的中文部分"""
    if not isinstance(s, str):
        return ""
    return "".join(re.findall(r"[\u4e00-\u9fa5]", s))

def process_json(json_path):
    if not os.path.isfile(json_path):
        print(f"文件不存在：{json_path}")
        return

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    modified = False

    # shapes 是一个 list
    shapes = data.get("shapes", [])
    
    for shape in shapes:
        old = str(shape.get("number", ""))
        new = str(shape.get("new_number", ""))

        chinese_old = extract_chinese(old)
        chinese_new = extract_chinese(new)

        # 判断中文部分是否一致
        if chinese_old != chinese_new:
            print(f"[修改] {json_path}: {new} → {old}")
            shape["new_number"] = old
            modified = True

    # 若有修改 → 写回文件
    if modified:
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    else:
        print(f"[无需修改] {json_path}")



# === 批处理 Excel + JSON ===
def process_excels(excel_dir, new_excel_dir, json_dir_root):
    for file in os.listdir(excel_dir):
        if not file.endswith(".xlsx"):
            continue

        excel_path = os.path.join(excel_dir, file)
        new_excel_path = os.path.join(new_excel_dir, file)
        os.makedirs(new_excel_dir, exist_ok=True)
        df = pd.read_excel(excel_path)

        print("\n处理 Excel:", excel_path)

        # 遍历每一行
        for idx, row in df.iterrows():
            old_id = str(row["设备ID"])
            new_id = str(row["设备去重后ID(匹配点数最多)"])

            # 需要修改 JSON 的情况
            if extract_chinese(new_id) != extract_chinese(old_id):
                # JSON 文件名假设为：设备ID.json 或来源图片同名
                json_name = str(row["文件名"]) + ".json"
                json_dir = json_dir_root +"/"+ re.split(r"\(",str(row["文件名"]))[0]
                json_path = os.path.join(json_dir, json_name)

                # 修改 JSON
                process_json(json_path)

                # Excel 回写：把“去重后ID”改回“设备ID”
                df.at[idx, "设备去重后ID(匹配点数最多)"] = old_id

                # 来源图片改回文件名（如果需要）
                df.at[idx, "来源图片"] = row["文件名"]

        # 保存修改后的 Excel
        df.to_excel(new_excel_path, index=False)
        print("Excel 已保存：", new_excel_path)


# === 主程序 ===
if __name__ == "__main__":
    excel_dir = "/mnt/sda/zhushihao/learning/tooools/dedup_excel/设备编号汇总最终结果420_1117"
    new_excel_dir = "/mnt/sda/zhushihao/learning/tooools/dedup_excel/设备编号汇总最终结果修复(2)420_1117"         # Excel 文件夹
    json_dir = "/mnt/sda/zhushihao/learning/tooools/dedup/dedup_420_images copy 2"  
    process_excels(excel_dir, new_excel_dir, json_dir)

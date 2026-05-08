import pandas as pd
import json
import os
from pathlib import Path

def batch_process_separated_folders(excel_root, json_root, output_root):
    # 如果输出目录不存在则创建
    if not os.path.exists(output_root):
        os.makedirs(output_root)
    if not os.path.exists(excel_root):
            print(f"⚠️ 警告：找不到文件夹，已跳过 - {excel_root}")
            return
    # 1. 获取所有 Excel 文件
    excel_files = [f for f in os.listdir(excel_root) if f.endswith('.xlsx') and not f.startswith('~$')]
    
    print(f"找到 {len(excel_files)} 个 Excel 文件。准备开始处理...")

    for excel_name in excel_files:
        excel_path = os.path.join(excel_root, excel_name)
        
        # 2. 定位对应的 JSON 文件夹
        # 假设：Excel 名为 "工程A.xlsx"，对应的文件夹名为 "工程A"
        folder_name = os.path.splitext(excel_name)[0]
        current_json_dir = os.path.join(json_root, folder_name)

        if not os.path.exists(current_json_dir):
            print(f"跳过：在 {json_root} 中找不到文件夹 [{folder_name}]")
            continue

        print(f"正在处理：{excel_name} <-> 文件夹：{folder_name}")
        
        # 3. 读取 Excel 并处理数据
        df = pd.read_excel(excel_path)
        
        # 核心逻辑：提取并匹配
        processed_df = process_logic(df, current_json_dir)
        
        # 4. 保存到指定的输出目录
        save_path = os.path.join(output_root, f"Result_{excel_name}")
        processed_df.to_excel(save_path, index=False)
        print(f"已保存结果至：{save_path}")

def process_logic(df, json_dir):
    # 这里的列名请根据你的实际 Excel 修改
    FILE_COL = '文件名' 
    DEVICE_COL = '设备ID'
    RESULT_COL = '过热结果'

    # 缓存 JSON 内容，避免同一 Excel 内重复读取同一个 JSON
    json_cache = {}

    def get_overheating_val(row):
        file_name = str(row[FILE_COL])
        device_id = str(row[DEVICE_COL])

        # 补全 .json 后缀
        if not file_name.lower().endswith('.json'):
            file_name += '.json'
        
        # 如果缓存里没有，则读取文件
        if file_name not in json_cache:
            json_path = os.path.join(json_dir, file_name)
            if os.path.exists(json_path):
                try:
                    with open(json_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        # 将该 JSON 内所有 label 存成字典 {label: result}
                        shapes_map = {
                            str(s.get('number')): s.get('overheating_result', '无字段') 
                            for s in data.get('shapes', [])
                        }
                        json_cache[file_name] = shapes_map
                except Exception as e:
                    print(f"读取 {file_name} 出错: {e}")
                    json_cache[file_name] = {}
            else:
                json_cache[file_name] = {}

        # 从缓存的 shapes 字典中根据设备 ID 获取结果
        return json_cache[file_name].get(device_id, "未找到设备")

    # 应用处理
    df[RESULT_COL] = df.apply(get_overheating_val, axis=1)
    return df

# --- 配置路径并运行 ---
# if __name__ == "__main__":
#     # 配置你的实际路径
    
#     folder = "/mnt/sda/zhushihao/learning/peidian/20260313_source"  # 替换为你的母文件夹路径，里面包含多个子文件夹，每个子文件夹对应一个 Excel 和 JSON 文件夹
#     # os.walk 会自动递归遍历所有层级
#     for root, dirs, files in os.walk(folder):
#         for dir_name in dirs:
#             # root 是当前所在的父目录，dir_name 是目标文件夹
#             input_dir = os.path.join(root, dir_name)
            
#             print(f"准备处理: {input_dir}")
#             # batch_process_json(input_dir, input_dir)
#             config = {
#                 "excel_root": input_dir+"/设备编号汇总最终结果",      # Excel 所在的文件夹
#                 "json_root": input_dir,  # JSON 文件夹所在的母文件夹
#                 "output_root": input_dir+"/设备编号汇总最终结果_添加过热"     # 结果保存位置
#             }

#             batch_process_separated_folders(**config)
import os
import json
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import PatternFill
import numpy as np
def save_deviceid(json_folder,save_path):
    records = []
    for filename in os.listdir(json_folder):
        if filename.endswith('.json'):
            base_name = os.path.splitext(filename)[0]
            json_path = os.path.join(json_folder, filename)
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    shapes = data.get('shapes', [])
                    for shape in shapes:
                        device_id = shape.get('number')
                        shape["new_number"] = shape["number"]  
                        # 过滤掉 None 或 空的device_id
                        if device_id is not None:
                            # 如果device_id是列表、字典、数组，转成字符
                            records.append({
                                '文件名': base_name,
                                '设备ID': device_id
                            })
                        else:
                            print(f"跳过无效设备ID: {device_id} 类型: {type(device_id)}")
            except Exception as e:
                print(f"处理文件 {filename} 出错: {e}")
            with open(json_path,'w',encoding='utf-8') as f:
                                json.dump(data,f,ensure_ascii=False,indent=4)
    if records:
        df = pd.DataFrame(records)
        df.to_excel(save_path, index=False)
        print("设备编号已导出到 设备编号汇总.xlsx")
    else:
        print("没有有效设备ID记录，未生成Excel文件。")
# 路径设置
def save_deviceid_jiaxin(json_folder,save_path):
    records = []
    for filename in os.listdir(json_folder):
        if filename.endswith('.json'):
            base_name = os.path.splitext(filename)[0]
            json_path = os.path.join(json_folder, filename)
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    shapes = data.get('results', [])
                    for shape in shapes:
                        device_id = shape.get('number')
                        shape["new_number"] = shape["number"]  
                        # 过滤掉 None 或 空的device_id
                        if device_id is not None:
                            # 如果device_id是列表、字典、数组，转成字符
                            records.append({
                                '文件名': base_name,
                                '设备ID': device_id
                            })
                        else:
                            print(f"跳过无效设备ID: {device_id} 类型: {type(device_id)}")
            except Exception as e:
                print(f"处理文件 {filename} 出错: {e}")
            with open(json_path,'w',encoding='utf-8') as f:
                                json.dump(data,f,ensure_ascii=False,indent=4)
    if records:
        df = pd.DataFrame(records)
        df.to_excel(save_path, index=False)
        print("设备编号已导出到 设备编号汇总.xlsx")
    else:
        print("没有有效设备ID记录，未生成Excel文件。")
def save_new_deviceid(json_folder,source_excel_path,target_excel_path):
    # 读取旧表
    if not os.path.exists(source_excel_path):
        print(f"旧表文件不存在: {source_excel_path}")
        return
    df = pd.read_excel(source_excel_path)

    # 创建一个映射：{文件名: [number0, number1, number2, ...]}
    number_map = {}

    # 遍历 JSON 文件收集编号信息
    for filename in os.listdir(json_folder):
        if filename.endswith('.json'):
            base_name = os.path.splitext(filename)[0]
            json_path = os.path.join(json_folder, filename)
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    numbers = []
                    for shape in data.get('shapes', []):
                        points = shape.get('points', [])
                        if points:
                            number = shape.get('new_number')
                            numbers.append(number if number else "")
                    number_map[base_name] = numbers
            except Exception as e:
                print(f"处理文件 {filename} 出错: {e}")

    # 为每一行添加新的“设备去重后ID”，通过文件名+索引来找
    new_ids = []
    file_count = {}

    for idx, row in df.iterrows():
        fname = row['文件名']
        if fname not in file_count:
            file_count[fname] = 0
        index = file_count[fname]  # 当前设备是第几个

        # 获取该索引对应的编号
        device_ids = number_map.get(fname, [])
        if index < len(device_ids):
            new_ids.append(device_ids[index])
        else:
            new_ids.append("")  # 如果找不到就留空

        file_count[fname] += 1  # 同一个文件的设备数累加

    # 添加列并保存
    df['设备去重后ID(匹配点数最多)'] = new_ids
    df.to_excel(target_excel_path, index=False)
    print("新列已添加到设备编号汇总_更新后.xlsx")
def save_new_deviceid_jiaxin(json_folder,source_excel_path,target_excel_path):
    # 读取旧表
    if not os.path.exists(source_excel_path):
        print(f"旧表文件不存在: {source_excel_path}")
        return
    df = pd.read_excel(source_excel_path)

    # 创建一个映射：{文件名: [number0, number1, number2, ...]}
    number_map = {}

    # 遍历 JSON 文件收集编号信息
    for filename in os.listdir(json_folder):
        if filename.endswith('.json'):
            base_name = os.path.splitext(filename)[0]
            json_path = os.path.join(json_folder, filename)
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    numbers = []
                    for shape in data.get('results', []):
                        points = shape.get('boundary_point', [])
                        if points:
                            number = shape.get('new_number')
                            numbers.append(number if number else "")
                    number_map[base_name] = numbers
            except Exception as e:
                print(f"处理文件 {filename} 出错: {e}")

    # 为每一行添加新的“设备去重后ID”，通过文件名+索引来找
    new_ids = []
    file_count = {}

    for idx, row in df.iterrows():
        fname = row['文件名']
        if fname not in file_count:
            file_count[fname] = 0
        index = file_count[fname]  # 当前设备是第几个

        # 获取该索引对应的编号
        device_ids = number_map.get(fname, [])
        if index < len(device_ids):
            new_ids.append(device_ids[index])
        else:
            new_ids.append("")  # 如果找不到就留空

        file_count[fname] += 1  # 同一个文件的设备数累加

    # 添加列并保存
    df['设备去重后ID(匹配点数最多)'] = new_ids
    df.to_excel(target_excel_path, index=False)
    print("新列已添加到设备编号汇总_更新后.xlsx")
def highlight(source_excel_path,target_excel_path):
    if not os.path.exists(source_excel_path):
        print(f"旧表文件不存在: {source_excel_path}")
        return
    df = pd.read_excel(source_excel_path)

    # 加载工作簿和工作表
    wb = load_workbook(source_excel_path)
    ws = wb.active

    # 设置高亮填充样式（黄色）
    highlight_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")

    # 查找列索引（从1开始）
    headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]
    id_col = headers.index("设备ID") + 1
    dedup_col = headers.index("设备去重后ID(匹配点数最多)") + 1

    # 遍历所有行（从第二行开始，第一行是标题）
    for row_idx in range(2, ws.max_row + 1):
        id_val = ws.cell(row=row_idx, column=id_col).value
        dedup_val = ws.cell(row=row_idx, column=dedup_col).value

        # 对比：不相等且都不为空时高亮
        if id_val and dedup_val and str(id_val) != str(dedup_val):
            ws.cell(row=row_idx, column=id_col).fill = highlight_fill

    # 保存结果到新文件
    wb.save(target_excel_path)
    print(f"已将变动的设备去重后ID高亮保存到：{target_excel_path}")

def extract_source(source_excel_path,target_excel_path):
# 读取原始表格
    if not os.path.exists(source_excel_path):
        print(f"旧表文件不存在: {source_excel_path}")
        return
    df = pd.read_excel(source_excel_path)

    # 构建“来源图片”列
    source_images = []

    for idx, row in df.iterrows():
        cur_filename = row['文件名']
        device_id = row['设备ID']
        dedup_id = row['设备去重后ID(匹配点数最多)']
        # 找出与当前行有相同设备ID和设备去重后ID的其它行
        matches = df[
            (df['设备ID'] == dedup_id) 
        ]
        # 收集其他文件名
        matched_files = matches['文件名'].unique()
        source_images.append(', '.join(matched_files))

    # 添加新列
    df['来源图片'] = source_images

    # 保存新文件
    df.to_excel(target_excel_path, index=False)
    print("已添加 '来源图片' 列")
# path = '/mnt/sda/zhushihao/learning/设备编号汇总_高亮.xlsx'
# extract_source(path)
# save_new_deviceid("/mnt/sda/zhushihao/learning/tooools/test_pair copy 6",'/mnt/sda/zhushihao/learning/tooools/设备编号汇总copy6.xlsx')
# highlight("/mnt/sda/zhushihao/learning/设备编号汇总_添加来源图片copy6.xlsx")
# extract_source("设备编号汇总_高亮copy6.xlsx")
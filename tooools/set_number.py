import os
import json
import cv2
from collections import Counter
from tqdm import tqdm
from json2excel import save_deviceid
import sys
folder_name = sys.argv[2] 
folder_root_path = sys.argv[1]  # 替换为你的JSON文件夹路径
json_root_path = sys.argv[3]  # 替换为你的JSON文件夹路径
folder_path = folder_root_path + folder_name  # 替换为你的JSON文件夹路径
json_path = json_root_path + folder_name  # 替换为你的JSON文件夹路径
target_excel_root_path = folder_root_path+"设备编号初始化/"
target_excel_path = target_excel_root_path+folder_name+'.xlsx'
os.makedirs(os.path.dirname(target_excel_path), exist_ok=True)
def set_serialnumber(json_path, label_counter=Counter()):
    json_files = [f for f in os.listdir(json_path) if f.endswith('.json')]
    for json_file in tqdm(json_files, desc="统计标签中"):
        json_path = os.path.join(json_path, json_file)
        try:
            with open(json_path, 'r+', encoding='utf-8') as f:
                data = json.load(f)
                shapes = data.get('shapes', [])
                for i, shape in enumerate(shapes):
                    label = shape.get('label')
                    points = shape.get('points', [])
                    if points:
                        label_counter[label] += 1
                        data['shapes'][i]['number'] = f"{label}{label_counter[label]}"
                f.seek(0)
                json.dump(data, f, ensure_ascii=False, indent=4)
                f.truncate()
        except Exception as e:
            print(f"处理文件 {json_path} 时出错: {e}")
# 设置包含json文件的文件夹路径
    for label, count in label_counter.items():
        print(f"{label}: {count}")
set_serialnumber(folder_path)
save_deviceid(folder_path,target_excel_path)
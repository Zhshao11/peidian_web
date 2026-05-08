import json
import os
import math
import numpy as np

def transform_and_reorder(points):
    """
    1. 将 [x, y] 变换为 [y, x]
    2. 根据极角对点进行排序，防止连线交叉
    """
    if not points or len(points) < 3:
        # 如果点太少，只做 XY 互换
        return [[p[1], p[0]] for p in points]
    
    # --- 步骤 1: 坐标互换 [x, y] -> [y, x] ---
    # 假设原始点是 [x, y]，变换后 p[0] 变成原来的 y，p[1] 变成原来的 x
    swapped_pts = [[p[1], p[0]] for p in points]
    
    # --- 步骤 2: 极角排序 (防止乱穿针) ---
    pts_array = np.array(swapped_pts)
    # 计算中心点
    centroid = np.mean(pts_array, axis=0)
    
    # 计算每个点相对于中心点的角度
    def get_angle(p):
        return math.atan2(p[1] - centroid[1], p[0] - centroid[0])
    
    # 按照角度排序
    sorted_points = sorted(swapped_pts, key=get_angle)
    return sorted_points

def batch_process_json_transform(folder_path="/mnt/sda/zhushihao/learning/peidian/配电图片（复件） copy"):
    # 获取目录下所有 json 文件
    json_files = [f for f in os.listdir(folder_path) if f.endswith('.json') and not f.startswith('transformed_')]
    
    if not json_files:
        print("未发现 JSON 文件，请检查路径。")
        return

    for file_name in json_files:
        file_path = os.path.join(folder_path, file_name)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 遍历每一个 shape
            if 'shapes' in data:
                for shape in data['shapes']:
                    if 'points' in shape:
                        # 执行变换和重排
                        shape['points'] = transform_and_reorder(shape['points'])
                
                # 保存结果，前缀改为 transformed_
                new_file_name = f"{file_name}"
                with open(os.path.join(folder_path, new_file_name), 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=4, ensure_ascii=False)
                print(f"处理完成: {file_name} -> {new_file_name} (坐标已互换并重排)")
            else:
                print(f"跳过: {file_name} (无 shapes 字段)")
                
        except Exception as e:
            print(f"处理 {file_name} 时出错: {e}")

if __name__ == "__main__":
    batch_process_json_transform()
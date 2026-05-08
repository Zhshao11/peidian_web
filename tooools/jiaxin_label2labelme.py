import json
import os

def rename_keys(data):
    """
    递归遍历 JSON 数据并修改指定的键名
    """
    if isinstance(data, dict):
        new_data = {}
        for key, value in data.items():
            # 执行键名替换逻辑
            new_key = key
            if key == "results":
                new_key = "shapes"
            elif key == "boundary_point":
                new_key = "points"
            
            # 递归处理值
            new_data[new_key] = rename_keys(value)
        return new_data
    elif isinstance(data, list):
        return [rename_keys(item) for item in data]
    else:
        return data

def batch_process_json(input_dir, output_dir):
    # 如果输出文件夹不存在，则创建
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"创建输出目录: {output_dir}")

    # 遍历输入文件夹中的所有文件
    files = [f for f in os.listdir(input_dir) if f.endswith('.json')]
    
    if not files:
        print("未在目录中找到 JSON 文件。")
        return

    print(f"开始处理，共找到 {len(files)} 个文件...")

    for filename in files:
        input_path = os.path.join(input_dir, filename)
        output_path = os.path.join(output_dir, filename)

        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 转换数据
            processed_data = rename_keys(data)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(processed_data, f, ensure_ascii=False, indent=4)
            
            print(f"已完成: {filename}")
        except Exception as e:
            print(f"处理文件 {filename} 时出错: {e}")

    print("\n所有文件处理完毕！")

# --- 配置区域 ---
# 你存放原始 JSON 的文件夹路径
# folder = "/mnt/sda/zhushihao/learning/peidian/20260313_source"  
# import os

# if __name__ == "__main__":
    
#     # os.walk 会自动递归遍历所有层级
#     for root, dirs, files in os.walk(folder):
#         for dir_name in dirs:
#             # root 是当前所在的父目录，dir_name 是目标文件夹
#             input_dir = os.path.join(root, dir_name)
            
#             print(f"准备处理: {input_dir}")
#             batch_process_json(input_dir, input_dir)
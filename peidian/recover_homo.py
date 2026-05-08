import os
import json

def recursive_batch_update(root_folder):
    processed_count = 0
    error_count = 0

    print(f"开始遍历目录: {root_folder} ...")

    # os.walk 会自动深入每一层子文件夹
    # root: 当前正在遍历的文件夹路径
    # dirs: 当前文件夹下的子文件夹列表
    # files: 当前文件夹下的文件列表
    for current_dir, dirs, files in os.walk(root_folder):
        
        for file in files:
            # 只处理 json 文件
            if file.lower().endswith('.json'):
                json_path = os.path.join(current_dir, file)
                
                try:
                    # 1. 读取
                    with open(json_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    has_changes = False
                    
                    # 2. 修改逻辑
                    if 'shapes' in data and isinstance(data['shapes'], list):
                        for shape in data['shapes']:
                            # 修改点 1: 将 new_number 重命名为 number
                            # 使用 pop 安全地取出并删除 new_number，如果不存在则返回 None
                            # shape['new_number'] = shape['number']
                            if 'new_number' in shape:
                                shape['new_number'] = shape['number']
                                has_changes = True
                            #     shape['number'] = shape.pop('new_number')
                            #     shape['new_number'] = ""  # 保持 new_number 字段存在但为空 
                            #     has_changes = True
                            
                            # 修改点 2: 强制将 change_points 设为 0
                            # 即使原来是 0，也会重写一次，保证逻辑统一
                            if shape.get('change_points') != 0:
                                shape['change_points'] = 0
                                has_changes = True

                    # 3. 只有当数据真正发生变化时才覆盖写入（减少磁盘IO，保护硬盘）
                    # 如果你不管有没有变都想强制刷一遍，可以把 if 去掉直接写
                    if has_changes:
                        with open(json_path, 'w', encoding='utf-8') as f:
                            json.dump(data, f, ensure_ascii=False, indent=2)
                        print(f"[已修改] {json_path}")
                        processed_count += 1
                    else:
                        # print(f"[跳过] 无需修改: {json_path}") # 想看跳过日志可以取消注释
                        pass

                except Exception as e:
                    print(f"!!! [读取/写入错误] {json_path}: {e}")
                    error_count += 1

    print(f"\n处理完毕 Summary:")
    print(f"---------------------------")
    print(f"成功修改文件数: {processed_count}")
    print(f"出现错误文件数: {error_count}")

# ================= 配置 =================
# 这里填你的根目录，脚本会自动把里面的子文件夹全翻一遍
root_directory = '/mnt/sda/zhushihao/learning/peidian/配电福建测试' 

if __name__ == "__main__":
    if os.path.exists(root_directory):
        recursive_batch_update(root_directory)
    else:
        print(f"错误：找不到路径 {root_directory}")
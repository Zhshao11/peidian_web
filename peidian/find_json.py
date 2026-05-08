import os
import shutil

# 设置路径
image_root_dir = '/sda/zhushihao/outputs/dedup_outputs(copy)'       # 包含若干子文件夹的图片根目录
# json_dir = '/sda/zhushihao/datasets/prm_image/test_dedup'            # 存放所有 JSON 标注文件的目录

# 遍历所有子文件夹
for subdir, _, files in os.walk(image_root_dir):
    #进入子文件夹内
    json_paths = []
    image_paths = []
    files_dir = image_root_dir + subdir
    for file in files:
        if file.lower().endswith(('.jpg', '.png', '.jpeg')):
            base_name = os.path.splitext(file)[0]
            json_filename = base_name + '.json'
            json_path = os.path.join(files_dir, json_filename)
            image_paths.extend(file)
            json_paths.extend(json_path)
    for i in range(len(image_paths)-1):
        for j in range(i+1,len(image_paths))




# 随机从文件夹里拿出image_num张图片和对应的json文件
import os
import shutil
import random
image_num = 420
seed = 992
random.seed(seed)  # 设置随机种子以确保可重复性
# 设置路径
source_folder = '/mnt/sda/Datasets/配电总数据集/images'  # 替换为你的源文件夹路径
source_json_folder = '/mnt/sda/Datasets/配电总数据集/labels'  # 替换为你的源 JSON 文件夹路径
target_folder = '/mnt/sda/zhushihao/learning/tooools/dedup/dedup_'+str(image_num)+'_seed'+str(seed)  # 替换为你的目标文件夹路径

# 创建目标文件夹（如不存在）
os.makedirs(target_folder, exist_ok=True)

# 收集所有 .jpg / .JPG 文件名（不含扩展名）
image_files = [f for f in os.listdir(source_folder) if f.lower().endswith('.jpg')]
image_names = [os.path.splitext(f)[0] for f in image_files]

# 确保文件数量足够
if len(image_names) < image_num:
    raise ValueError(f"源文件夹中只有 {len(image_names)} 张图片，少于 {image_num} 张。")

# 随机选取 image_num 张图片（不重复）
selected_names = random.sample(image_names, image_num)

# 开始拷贝图片和对应 json
for name in selected_names:
    # 查找原始图片文件（可能是 .jpg 或 .JPG）
    for ext in ['.jpg', '.JPG']:
        img_src = os.path.join(source_folder, name + ext)
        if os.path.exists(img_src):
            break
    else:
        print(f'未找到图片文件：{name}.jpg 或 {name}.JPG')
        continue

    # 查找 JSON 文件（统一假设为 .json 小写）
    json_src = os.path.join(source_json_folder, name + '.json')
    if not os.path.exists(json_src):
        print(f'未找到对应 JSON 文件：{name}.json')
        continue

    # 构建目标路径
    img_dst = os.path.join(target_folder, os.path.basename(img_src))
    json_dst = os.path.join(target_folder, name + '.json')

    # 拷贝文件
    shutil.copy(img_src, img_dst)
    shutil.copy(json_src, json_dst)

print(f"成功拷贝 {len(selected_names)} 对图片和 JSON 到: {target_folder}")

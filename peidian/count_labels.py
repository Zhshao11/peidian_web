import json
import os

from keras.src.ops import shape
from tqdm import tqdm
folder_path = '/mnt/sda/zhushihao/learning/peidian/配电图片homo_55'

# 获取所有文件名
all_files = os.listdir(folder_path)

# 筛选出 JSON 和图像文件
json_files = [f for f in all_files if f.endswith('.json')]
image_files = [f for f in all_files if f.endswith(('.jpg', '.png', '.jpeg'))]
image_names = [os.path.splitext(f)[0] for f in image_files]
label_count = 0
for i in tqdm(range(len(image_names)), desc='Counting'):
    # 任选一个文件进行匹配（这里以第一个为例）
    image_name = image_names[i]
    json_path = image_name + '.json'
    image_path = image_name + '.jpg'
    json_file = os.path.join(folder_path, json_path)
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    shape = data['shapes']
    for shape in data['shapes']:
        try:
            dedup = shape['dedup']
            # if dedup == 0:
            #     label_count = label_count+ 1  # 每个 shape 就是一个标注
        except:
            # continue
            label_count = label_count+1
print("Label 数量:", label_count)
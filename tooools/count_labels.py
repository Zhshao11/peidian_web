import os
import json
import cv2
from collections import Counter
from tqdm import tqdm
import time
# 统计文件夹内部件数量（文件夹>子文件夹>json文件）
# 设置包含json文件的文件夹路径
root_folder = "/mnt/sda/zhushihao/learning/peidian/配电图片homo_55"  
label_counter = Counter()
count_img = 0
for subdir in os.listdir(root_folder):
    folder_path = os.path.join(root_folder,subdir)
    # folder_path = '/mnt/sda/Datasets/配电总数据集/labels'  # 替换为你的JSON文件夹路径


    
    if os.path.isdir(folder_path):
        json_files = [f for f in os.listdir(folder_path) if f.endswith('.json')]
    # json_files = [f for f in os.listdir(folder_path) if f.endswith('.json')]

    for json_file in tqdm(json_files, desc="统计标签中"):
        json_path = os.path.join(folder_path, json_file)

        # 自动寻找对应图像文件
        image_path = None
        base_name = os.path.splitext(json_file)[0]
        for ext in ['.jpg', '.png', '.jpeg','.JPG']:
            candidate = os.path.join(folder_path, base_name + ext)
            if os.path.exists(candidate):
                image_path = candidate
                count_img += 1
                break

        if not image_path:
            print(f"未找到 {json_file} 对应图像，跳过")
            continue

        img = cv2.imread(image_path)
        if img is None:
            print(f"图像读取失败: {image_path}")
            continue
        h, w = img.shape[:2]

        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                shapes = data.get('shapes', [])
                for shape in shapes:
                    label = shape.get('label')
                    if(label == "断路器"):
                        print(json_path)
                        print("=============================================")
                        time.sleep(2000)
                    dedup = shape.get('dedup')
                    points = shape.get('points', [])
                    # if not points or label is None:
                    #     continue
                    # 判断边界：计算在外面的点占比

                        # 判断 dedup 不含 1（全部为0或无）
                    # if points:
                    if isinstance(dedup, list):
                        if 1 not in dedup:
                            label_counter[label] += 1
                    elif dedup != 1:  # 若是单个值
                        label_counter[label] += 1

        except Exception as e:
            print(f"处理文件 {json_file} 时出错: {e}")

    # 打印结果
print("\n标签统计结果：")
print("图像数量:", count_img)
for label, count in label_counter.items():
    print(f"{label}: {count}")


# # 统计文件夹内部件数量（文件夹>json文件）
# # for subdir in os.listdir(root_folder):
# #     folder_path = os.path.join(root_folder,subdir)
# folder_path = '/mnt/sda/Datasets/配电总数据集/labels'  # 替换为你的JSON文件夹路径
# label_counter = Counter()
# if os.path.isdir(folder_path):
#     json_files = [f for f in os.listdir(folder_path) if f.endswith('.json')]
# # json_files = [f for f in os.listdir(folder_path) if f.endswith('.json')]

# for json_file in tqdm(json_files, desc="统计标签中"):
#     json_path = os.path.join(folder_path, json_file)

#     # 自动寻找对应图像文件
#     image_path = None
#     base_name = os.path.splitext(json_file)[0]
#     for ext in ['.jpg', '.png', '.jpeg','.JPG']:
#         candidate = os.path.join("/mnt/sda/Datasets/配电总数据集/images", base_name + ext)
#         if os.path.exists(candidate):
#             image_path = candidate
#             break

#     if not image_path:
#         print(f"未找到 {json_file} 对应图像，跳过")
#         continue

#     img = cv2.imread(image_path)
#     if img is None:
#         print(f"图像读取失败: {image_path}")
#         continue
#     h, w = img.shape[:2]

#     try:
#         with open(json_path, 'r', encoding='utf-8') as f:
#             data = json.load(f)
#             shapes = data.get('shapes', [])
#             for shape in shapes:
#                 label = shape.get('label')
#                 dedup = shape.get('dedup')
#                 points = shape.get('points', [])
#                 # if not points or label is None:
#                 #     continue
#                 # 判断边界：计算在外面的点占比

#                     # 判断 dedup 不含 1（全部为0或无）
#                 # if points:
#                 if isinstance(dedup, list):
#                     if 1 not in dedup:
#                         label_counter[label] += 1
#                 elif dedup != 1:  # 若是单个值
#                     label_counter[label] += 1

#     except Exception as e:
#         print(f"处理文件 {json_file} 时出错: {e}")

# # 打印结果
# print("\n标签统计结果：")
# for label, count in label_counter.items():
#     print(f"{label}: {count}")
# # import os
# # import pandas as pd
# # from collections import defaultdict

# # folder_path = "/mnt/sda/zhushihao/learning/tooools/dedup_excel/设备编号汇总最终结果"  # 修改为你的Excel文件路径

# # # 设备分类关键词与类别对应关系（根据你的类别调整）
# # category_map = {
# #     "瓷横担": "瓷横担",
# #     "变压器中（低）压套管": "变压器中（低）压套管",
# #     "跌落式熔断器": "跌落式熔断器",
# #     "阀式避雷器": "阀式避雷器",
# #     "断路器": "断路器",
# #     "氧化性避雷器": "氧化性避雷器",
# #     "瓷刀闸": "瓷刀闸",
# #     "避雷器": "避雷器",
# #     "支柱绝缘子": "支柱绝缘子",
# #     "悬式玻璃绝缘子": "悬式玻璃绝缘子",
# #     "复合空气间隙避雷器": "复合空气间隙避雷器",
# #     "复合刀闸": "复合刀闸",
# #     "复合支柱绝缘子": "复合支柱绝缘子"
# #     # 根据需要添加更多
# # }

# # def classify_device_id(device_id):
# #     for keyword in category_map:
# #         if device_id == keyword:
# #             return category_map[keyword]
# #         if device_id.startswith(keyword):
# #             return category_map[keyword]
# #     return "其他"


# # # 用来累计所有文件的分类数量（不用去重）
# # category_count = defaultdict(int)

# # for filename in os.listdir(folder_path):
# #     if filename.endswith(".xlsx"):
# #         file_path = os.path.join(folder_path, filename)
# #         try:
# #             df = pd.read_excel(file_path, engine='openpyxl')
# #             if '设备去重后ID(匹配点数最多)' in df.columns:
# #                 ids = df['设备去重后ID(匹配点数最多)'].dropna().astype(str)
# #             else:
# #                 ids = df.iloc[:, 0].dropna().astype(str)

# #             # 单个文件内部去重
# #             unique_ids = set(ids)

# #             # 统计该文件内每个类别出现次数（不去重同一类别多次出现也只计1次）
# #             file_category_count = defaultdict(int)
# #             for device_id in unique_ids:
# #                 category = classify_device_id(device_id)
# #                 file_category_count[category] += 1

# #             # 累加所有文件的统计（这里不去重，不同文件中同类别会累加）
# #             for cat, count in file_category_count.items():
# #                 category_count[cat] += count

# #         except Exception as e:
# #             print(f"读取文件失败：{filename}，错误信息：{e}")

# # print("各类别设备ID总数（每个文件内去重，不同文件间不去重累加）：")
# # for category, count in category_count.items():
# #     print(f"{category}: {count}")

# # import os
# # import pandas as pd

# # # 设置Excel文件夹路径
# # folder_path = '/mnt/sda/zhushihao/learning/tooools/dedup_excel/设备编号汇总最终结果'  # 替换为你的实际路径

# # # 遍历所有Excel文件
# # for file in os.listdir(folder_path):
# #     if file.endswith('.xlsx'):
# #         file_path = os.path.join(folder_path, file)
# #         try:
# #             df = pd.read_excel(file_path)

# #             # 检查是否包含关键列
# #             if '设备ID' in df.columns and '设备去重后ID(匹配点数最多)' in df.columns:
# #                 found_mismatch = False
# #                 for idx, row in df.iterrows():
# #                     dev_id = str(row['设备ID'])
# #                     dedup_id = str(row['设备去重后ID(匹配点数最多)'])

# #                     if pd.notna(dev_id) and pd.notna(dedup_id):
# #                         if dev_id[:2] != dedup_id[:2]:
# #                             if not found_mismatch:
# #                                 print(f"\n文件：{file} 中存在前缀不一致的行：")
# #                                 found_mismatch = True
# #                             print(f"  行号：{idx + 2}，设备ID：{dev_id}，去重后ID：{dedup_id}")
# #         except Exception as e:
# #             print(f"读取文件 {file} 出错：{e}")

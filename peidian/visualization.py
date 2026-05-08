import json
import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
from tqdm import tqdm
k = 0
def visualize_polygons(json_path, image_path, save_path=None):
    # 读取图像
    global k
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Image not found: {image_path}")

    # BGR 转 RGB 方便 matplotlib 显示
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # 读取 json 文件
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # # 遍历每个 shape
    for idx,shape in enumerate(data['results']):
    #     points = shape['points']
    #     points = np.array(points, dtype=np.int32)
    #     cv2.polylines(img_rgb, [points], isClosed=True, color=(255, 0, 0), thickness=2)
    #
    #     # 可视化每个顶点
    #     for pt in points:
    #         cv2.circle(img_rgb, tuple(pt), radius=5, color=(0, 255, 0), thickness=-1)
    #     center = np.mean(points, axis=0).astype(int)
    #     # 在多边形中心绘制编号
    #     cv2.putText(img_rgb, str(idx), tuple(center), cv2.FONT_HERSHEY_SIMPLEX,
    #                 fontScale=0.8, color=(0, 0, 255), thickness=2)
        try:
            dedup = shape['dedup']
            if 1 not in dedup:
            # 绘制多边形轮廓
                points = shape['points']
                points = np.array(points, dtype=np.int32)
                cv2.polylines(img_rgb, [points], isClosed=True, color=(255, 0, 0), thickness=2)
                k = k+1
                # 可视化每个顶点
                for pt in points:
                    cv2.circle(img_rgb, tuple(pt), radius=5, color=(0, 255, 0), thickness=-1)
                center = np.mean(points, axis=0).astype(int)
        # 在多边形中心绘制编号
                cv2.putText(img_rgb, str(idx), tuple(center), cv2.FONT_HERSHEY_SIMPLEX,
                    fontScale=0.8, color=(0, 0, 255), thickness=2)
        except:
            # k = k+1
            continue

    if save_path:
        plt.savefig(save_path, bbox_inches='tight')
    # 这段替代 plt 的保存方式
        img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_BGR2RGB)  # 转回 BGR 格式
        cv2.imwrite(save_path, img_bgr)  # 覆盖原图
    # plt.show()

# 示例用法
if __name__ == "__main__":

    folder_path = '/mnt/sda/zhushihao/learning/peidian/配电图片homo_test/defect_1'

    # 获取所有文件名
    all_files = os.listdir(folder_path)
    # global k
    # 筛选出 JSON 和图像文件
    json_files = [f for f in all_files if f.endswith('.json')]
    image_files = [f for f in all_files if f.endswith(('.jpg', '.png', '.jpeg'))]
    image_names = [os.path.splitext(f)[0] for f in image_files]
    for i in tqdm(range(len(image_names)),desc = 'Visualizing'):
    # 任选一个文件进行匹配（这里以第一个为例）
        image_name = image_names[i]
        json_path = image_name + '.json'
        image_path = image_name + '.jpg'
        json_file = os.path.join(folder_path, json_path)
        image_file = os.path.join(folder_path, image_path)
        visualize_polygons(json_file, image_file,save_path=image_file)
    print(k)
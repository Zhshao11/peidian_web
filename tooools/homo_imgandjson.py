import cv2
import json
import os
import numpy as np

def apply_affine_transform(image_path, json_path, save_img_path, save_json_path, H):
    """
    图像通过传入的仿射变换矩阵H进行变换，并同步更新标注

    :param image_path: 原图路径
    :param json_path: 标签路径（labelme格式）
    :param save_img_path: 变换后图像保存路径
    :param save_json_path: 变换后标签保存路径
    :param H: 2x3 仿射变换矩阵
    """
    # 读取图像
    image = cv2.imread(image_path)
    h, w = image.shape[:2]

    # 应用仿射变换到图像
    transformed_image = cv2.warpAffine(image, H, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    # 读取标注
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 更新标注点
    updated_shapes = []
    for shape in data.get('shapes', []):
        new_points = []
        for point in shape['points']:
            x, y = point
            new_x = H[0, 0]*x + H[0, 1]*y + H[0, 2]
            new_y = H[1, 0]*x + H[1, 1]*y + H[1, 2]
            new_points.append([new_x, new_y])
        shape['points'] = new_points
        updated_shapes.append(shape)

    # 更新 JSON
    data['shapes'] = updated_shapes

    # 保存图像和标注
    os.makedirs(os.path.dirname(save_img_path), exist_ok=True)
    cv2.imwrite(save_img_path, transformed_image)

    os.makedirs(os.path.dirname(save_json_path), exist_ok=True)
    with open(save_json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    print(f"完成仿射变换并保存：\n图像 -> {save_img_path}\n标签 -> {save_json_path}")

# 示例使用
H = np.array([
    [ 1.0531, -0.1385,  43.98],
    [ 0.1385,  1.0531, -38.97]
], dtype=np.float32)
apply_affine_transform("input.jpg", "input.json", "output.jpg", "output.json", H)
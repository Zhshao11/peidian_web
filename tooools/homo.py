import os
import json
import cv2
import random
import numpy as np

def apply_random_crop_and_resize(image_path, json_path, save_img_path, save_json_path,index):
    """
    图像随机裁剪、放大、旋转、颜色扰动、水平翻转，并同步更新标注

    :param image_path: 原图路径
    :param json_path: 标签路径（labelme格式）
    :param save_img_path: 变换后图像保存路径
    :param save_json_path: 变换后标签保存路径
    :param scale_range: 裁剪区域比例范围
    """
    # 读取图像
    image = cv2.imread(image_path)
    h, w = image.shape[:2]
    if index < 3:
        scale = random.uniform(0.65,0.9)
    else:
        scale = random.uniform(0.4,0.65)
    # 裁剪比例 scale 随机在图像上裁剪scale大小的图像
    # scale = random.uniform(scale_range[0], scale_range[1])
    crop_w = int(w * scale)
    crop_h = int(h * scale)

    # 裁剪坐标 
    x1 = random.randint(0, w - crop_w)
    y1 = random.randint(0, h - crop_h)
    x2 = x1 + crop_w
    y2 = y1 + crop_h
    cropped_image = image[y1:y2, x1:x2]

    # 标注同步更新
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    updated_shapes = []
    for shape in data.get('shapes', []):
        new_points = []
        for point in shape['points']:
            x, y = point
            if x1 <= x <= x2 and y1 <= y <= y2:
                new_x = (x - x1) * w / (x2 - x1)
                new_y = (y - y1) * h / (y2 - y1)
                new_points.append([new_x, new_y])
        if new_points:
            shape['points'] = new_points
            updated_shapes.append(shape)

    # resize to original size
    resized_image = cv2.resize(cropped_image, (w, h), interpolation=cv2.INTER_LINEAR)

    # === 额外增强 ===

    # 1. 随机水平翻转
    if index < 3:
        if random.random() < 0.3:
            resized_image = cv2.flip(resized_image, 1)
            for shape in updated_shapes:
                for pt in shape['points']:
                    pt[0] = w - pt[0]
    else:
        if random.random() < 0.7:
            resized_image = cv2.flip(resized_image, 1)
            for shape in updated_shapes:
                for pt in shape['points']:
                    pt[0] = w - pt[0]

    # 2. 随机旋转 ±15°
    if index < 3:
        angle = random.uniform(-25, 25)
    else:
        angle = random.uniform(-50, -25) if random.random() < 0.5 else random.uniform(25, 50)
    # angle = random.uniform(-50, 50)
    # angle = -10
    M = cv2.getRotationMatrix2D((w/2, h/2), angle, 1.0)
    rotated_image = cv2.warpAffine(resized_image, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    for shape in updated_shapes:
        new_pts = []
        for x, y in shape['points']:
            new_x = M[0, 0]*x + M[0, 1]*y + M[0, 2]
            new_y = M[1, 0]*x + M[1, 1]*y + M[1, 2]
            new_pts.append([new_x, new_y])
        shape['points'] = new_pts

    # 3. 亮度/对比度扰动
    # alpha = random.uniform(0.8, 1.2)  # 对比度
    # beta = random.randint(-20, 20)   # 亮度
    # final_image = cv2.convertScaleAbs(rotated_image, alpha=alpha, beta=beta)

    # 更新 JSON
    data['shapes'] = updated_shapes

    # 保存
    os.makedirs(os.path.dirname(save_img_path), exist_ok=True)
    cv2.imwrite(save_img_path, rotated_image)

    os.makedirs(os.path.dirname(save_json_path), exist_ok=True)
    with open(save_json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    print(f"完成增强并保存：\n图像 -> {save_img_path}\n标签 -> {save_json_path}")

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


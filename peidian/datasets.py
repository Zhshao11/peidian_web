# import sys
# # 导入 load_data.py 文件中的内容
# import cv2
# import os
# import numpy as np
# def rename_images_in_folder(folder_path):
#     # 遍历文件夹中的所有文件
#     for root, dirs, files in os.walk(folder_path):
#         # 对每个文件进行处理
#         for i, file_name in enumerate(files):
#             # 只处理图片文件（根据扩展名判断，支持JPG、JPEG、PNG等）
#             if file_name.lower().endswith(('jpg', 'jpeg', 'png')):
#                 for i in range(2,7):
#                     path = os.path.join(root,file_name)
#                     image = cv2.imread(path)
#                     width, height = image.shape[:2]
#                     corners = np.array([[0, 0], [0, height], [width, 0], [width, height]], dtype=np.float32)
#                     warp = np.random.randint(-224, 224, size=(4, 2)).astype(np.float32)
#
#                     # get the corresponding warped image
#                     M = cv2.getPerspectiveTransform(corners, corners + warp)
#                     warped = cv2.warpPerspective(src=image, M=M,
#                                                  dsize=(image.shape[1], image.shape[0]))  # return an image type
#                     new_file_name = str(i)+'.JPG'
#                     image_path = os.path.join(root,new_file_name)
#                     cv2.imwrite(image_path,warped)
#                     new_txt_name = 'H1_'+str(i)+'.txt'
#                     txt_path = os.path.join(root, new_txt_name)
#                     with open(txt_path, "w") as file:
#                         for row in M:
#                             file.write("\t".join([str(val) for val in row]) + "\n")
# # 你需要处理的文件夹路径
# folder_path = "/sda/Datasets/test (copy)"
#
# # 调用函数进行重命名
# rename_images_in_folder(folder_path)
#
# import cv2
# import numpy as np
# import matplotlib.pyplot as plt
#
# # 读取输入图像
# image = cv2.imread('/sda/Datasets/image/warp_image/1.JPG')
#
# # 定义单应矩阵（这里使用一个示例矩阵，你可以根据实际需要提供）
# H = np.array([
#     [1, 0, 0],
#     [0, 1, 0],
#     [0, 0, 1]
# ], dtype=np.float32)
#
# # 获取图像的尺寸
# height, width = image.shape[:2]
#
# # 使用单应矩阵进行透视变换
# warped_image = cv2.warpPerspective(image, H, (width, height))
#
# # 显示原图和变换后的图像
# plt.figure(figsize=(10,5))
#
# plt.subplot(1, 2, 1)
# plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
# plt.title("Original Image")
# plt.axis('off')
#
# plt.subplot(1, 2, 2)
# plt.imshow(cv2.cvtColor(warped_image, cv2.COLOR_BGR2RGB))
# plt.title("Warped Image")
# plt.axis('off')
#
# plt.show()
#
# # 如果你想保存结果，可以使用
# cv2.imwrite('/sda/Datasets/image/warp_image/warped_image.jpg', warped_image)
import cv2
import numpy as np
import random
import matplotlib.pyplot as plt



# 随机生成一个单应矩阵
def generate_random_homography(image):
    # 随机生成一个缩放因子
    height, width = image.shape[:2]
    scale = random.uniform(0.5, 1.5)

    # 随机旋转角度
    angle = random.uniform(-180, 180)

    # 获取旋转+缩放矩阵（2x3）
    rot_affine = cv2.getRotationMatrix2D((width / 2, height / 2), angle, scale)  # 返回 2x3 矩阵

    # 转换为 3x3 单应矩阵
    H = np.vstack([rot_affine, [0, 0, 1]])  # 现在 H 是 3x3

    # 随机生成平移（应用于 3x3 矩阵）
    tx = random.uniform(-0.5, 0.5) * width
    ty = random.uniform(-0.5, 0.5) * height

    p1 = random.uniform(-0.0001,0.0001)
    p2 = random.uniform(-0.0001,0.0001)
    # 构造平移矩阵
    T = np.array([
        [1, 0, tx],
        [0, 1, ty],
        [p1, p2, 1]
    ])

    # 将旋转缩放和平移结合
    H = T @ H  # 注意顺序：先做旋转缩放，再做平移

    return H
def count_black_pixels(image):
    # 假设黑色像素为 R=G=B=0 的像素
    if image.ndim == 2:
        return np.sum(image == 0)
    else:
        return np.sum(np.all(image == [0, 0, 0], axis=-1))


def apply_homography_and_check(image, H, max_black_percentage=0.5):
    # 获取原图像素数
    height, width = image.shape[:2]
    original_pixel_count = height * width

    # 对原图应用单应矩阵（透视变换）
    transformed_image = cv2.warpPerspective(image, H, (width, height))

    # 计算变换后的图像中的黑色像素
    black_pixels = count_black_pixels(transformed_image) - count_black_pixels(image)

    # 计算黑色像素占比
    black_percentage = black_pixels / original_pixel_count

    # 判断黑色像素占比是否超过限制
    if black_percentage > max_black_percentage:
        return False, transformed_image  # 返回 False，表示不符合要求
    else:
        return True, transformed_image  # 返回 True，表示符合要求
# 读取输入图像
image = cv2.imread('/sda/Datasets/image/warp_image/3.JPG')

# 获取图像的尺寸
height, width = image.shape[:2]
while(True):
    H = generate_random_homography(image)
    valid, transformed_image = apply_homography_and_check(image, H)
    if valid:
        break
# 显示原图和变换后的图像
plt.figure(figsize=(10, 5))

plt.subplot(1, 2, 1)
plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
plt.title("Original Image")
plt.axis('off')

plt.subplot(1, 2, 2)
plt.imshow(cv2.cvtColor(transformed_image, cv2.COLOR_BGR2RGB))
plt.title("Warped Image")
plt.axis('off')

plt.show()

# 如果你想保存结果，可以使用
cv2.imwrite('/sda/Datasets/image/warp_image/warped_image3.jpg', transformed_image)


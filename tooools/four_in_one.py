# from PIL import Image, ImageDraw, ImageFont
# import numpy as np
# import os
#
# def merge_images_with_labels(image_paths, gap=5, save_path="merged_image.jpg", font_path=None):
#     """
#     将四张图片合并为一张，图片之间有间隔，并在每张图片底部居中标注文件名
#     :param image_paths: 图片路径列表，要求四张图片
#     :param gap: 间隔像素
#     :param save_path: 保存的合成图片路径
#     :param font_path: 字体文件路径（可选）
#     """
#     assert len(image_paths) == 4, "必须提供四张图片"
#
#     # 加载图片
#     images = [Image.open(p) for p in image_paths]
#
#     # 统一图片大小（取所有图片的最小宽高）
#     min_width = min(img.width for img in images)
#     min_height = min(img.height for img in images)
#     images = [img.resize((min_width, min_height)) for img in images]
#
#     # 计算文字区域高度
#     text_height = 40  # 文字高度，可调整
#
#     # 计算合成图的大小
#     total_width = min_width * 2 + gap
#     total_height = min_height * 2 + gap + text_height
#
#     # 创建空白画布（白色背景）
#     merged_image = Image.new("RGB", (total_width, total_height), (255, 255, 255))
#     draw = ImageDraw.Draw(merged_image)
#
#     # 载入字体（如果没有指定字体路径，则使用默认字体）
#     if font_path and os.path.exists(font_path):
#         font = ImageFont.truetype(font_path, 80)
#     else:
#         font = ImageFont.load_default(30)
#
#     # 粘贴四张图片
#     positions = [
#         (0, 0),  # 左上
#         (min_width + gap, 0),  # 右上
#         (0, min_height + gap),  # 左下
#         (min_width + gap, min_height + gap)  # 右下
#     ]
#     for i, (img, pos) in enumerate(zip(images, positions)):
#         merged_image.paste(img, pos)
#
#         # 获取图片名称
#         filename = os.path.basename(image_paths[i])
#
#         # 计算文字的起始位置，使其居中对齐
#         text_x = pos[0] + (min_width - draw.textlength(filename, font=font)) // 2
#         text_y = pos[1] + min_height   # 文字放在图片下方，间隔 5 像素
#
#         # 绘制文件名
#         draw.text((text_x, text_y), filename, fill=(0, 0, 0), font=font)
#
#     # 保存合成图片
#     merged_image.save(save_path)
#     print(f"合成图片已保存至 {save_path}")
#
# # 示例使用
# image_paths = ["/sda/zhushihao/datasets/osp_olg.png", "/sda/zhushihao/datasets/osplg.png","/sda/zhushihao/datasets/sp_olg.png", "/sda/zhushihao/datasets/splg.png"]
# merge_images_with_labels(image_paths, gap=40, save_path="output.jpg", font_path="arial.ttf")
from PIL import Image
import os


def merge_images_from_folder(folder_path, rows=2, cols=3, padding=20, bg_color=(255, 255, 255),
                             save_path="/sda/zhushihao/outputs/merged_output2.jpg"):
    # 获取文件夹中所有图片文件
    image_files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg','.JPG', '.jpeg', '.png', '.bmp', '.tiff','.ppm'))]

    # 确保至少有6张图
    if len(image_files) < rows * cols:
        raise ValueError(f"需要至少 {rows * cols} 张图片，但找到 {len(image_files)} 张。")

    # 选取前 rows*cols 张图片
    image_files = image_files[:rows * cols]
    image_paths = [os.path.join(folder_path, f) for f in image_files]

    # 读取图像
    images = [Image.open(p) for p in image_paths]

    # 将所有图片统一成相同大小（以第一张为准）
    base_width, base_height = images[0].size
    images = [img.resize((base_width, base_height)) for img in images]

    # 创建画布
    total_width = cols * base_width + (cols - 1) * padding
    total_height = rows * base_height + (rows - 1) * padding
    merged_img = Image.new("RGB", (total_width, total_height), bg_color)

    # 粘贴图片
    for idx, img in enumerate(images):
        row = idx // cols
        col = idx % cols
        x = col * (base_width + padding)
        y = row * (base_height + padding)
        merged_img.paste(img, (x, y))

    # 保存并返回结果
    merged_img.save(save_path)
    print(f"拼接完成，保存为：{save_path}")
    return merged_img


# 示例用法
folder_path = "/sda/zhushihao/datasets/hpatches-sequences-release/v_home"  # 替换成你的文件夹路径
merge_images_from_folder(folder_path)
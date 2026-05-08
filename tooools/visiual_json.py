import json
import cv2
import numpy as np
import os
from PIL import Image, ImageDraw, ImageFont

def draw_single_label_accurate(bgr_img, text, shape_pts, font_path="/mnt/sda/zhushihao/learning/tooools/simhei.ttf", font_size=24):
    """在图片上绘制单个带半透明黑底的中文标签，位置稳健且准确"""
    img_pil = Image.fromarray(cv2.cvtColor(bgr_img, cv2.COLOR_BGR2RGB)).convert("RGBA")
    overlay = Image.new("RGBA", img_pil.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)
    
    try: 
        font = ImageFont.truetype(font_path, font_size)
    except: 
        font = ImageFont.load_default()

    # --- 1. 计算文本的实际像素尺寸 ---
    text_bbox = font.getbbox(str(text))
    tw, th = text_bbox[2] - text_bbox[0], text_bbox[3] - text_bbox[1]

    # --- 2. 找到形状的外接矩形 ---
    # shape_rect 为 (x, y, w, h)
    x_rect, y_rect, w_rect, h_rect = cv2.boundingRect(shape_pts)

    # --- 3. 计算理想的文本位置 (放在形状外侧顶部上方 10 像素) ---
    text_x = x_rect
    text_y = y_rect - th - 10 

    # --- 4. 【关键】安全检查：防止文本背景框超出图片顶部边缘 ---
    # 定义文本背景框的像素范围 [x1, y1, x2, y2] (带上下左右各4像素的padding)
    label_box_y1 = text_y - 4
    
    # 如果超出顶部
    if label_box_y1 < 0:
        # 则尝试将标签平移到物体内部上方 (离物体内边缘 +5 像素)
        text_y = y_rect + 5
        label_box_y1 = text_y - 4
        
        # 如果物体本身高度都不够放一个标签，则强制放到物体外侧最下方
        if y_rect + h_rect < y_rect + th + 10:
             text_y = y_rect + h_rect + 5
             # 重新计算坐标
             label_box_y1 = text_y - 4

    # 最终确定的文字起始坐标
    final_pos = (text_x, text_y)
    
    # --- 5. 绘制背景和文字 ---
    final_bbox = [text_x - 4, text_y - 4, text_x + tw + 4, text_y + th + 4]
    
    # 绘制半透明黑底
    draw.rectangle(final_bbox, fill=(0, 0, 0, 160))
    # 画白字
    draw.text(final_pos, str(text), font=font, fill=(255, 255, 255))
    
    combined = Image.alpha_composite(img_pil, overlay).convert("RGB")
    return cv2.cvtColor(np.array(combined), cv2.COLOR_RGB2BGR)


def generate_single_device_images(image_path, json_path, base_output_dir="/mnt/sda/zhushihao/learning/peidian/test/10kV龙联线(707)-逆风潭支线/vis"):
    """主函数：读取单张图和JSON，将每个设备单独画在一张图上并保存"""
    
    base_img = cv2.imread(image_path)
    if base_img is None:
        print(f"[错误] 无法读取图片: {image_path}")
        return
        
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    shapes = data.get('shapes', [])
    if not shapes:
        print(f"[跳过] JSON中没有找到 shapes 数据: {json_path}")
        return

    # 创建输出文件夹
    image_name = os.path.splitext(os.path.basename(image_path))[0]
    save_dir = os.path.join(base_output_dir, image_name)
    os.makedirs(save_dir, exist_ok=True)
    
    print(f"正在稳健处理 [{image_name}]，共发现 {len(shapes)} 个设备...")

    # 【新增逻辑】：创建一个字典，用来记录每个标签名称出现的次数
    name_counter = {}

    # 遍历每个设备，单独画图
    for i, shape in enumerate(shapes):
        points = shape.get('points')
        new_number = shape.get('new_number', f"unknown_{i}")
        
        if not points: 
            continue

        # 【核心逻辑】：全新的原图副本！
        canvas = base_img.copy()

        # 准备坐标数据
        pts = np.array(points, dtype=np.int32)
        
        # 绘制唯一的轮廓 (例如用鲜艳的绿色，线宽3)
        cv2.polylines(canvas, [pts], isClosed=True, color=(0, 255, 0), thickness=3)

        # 绘制唯一的标签 (调用修正后的稳健函数)
        canvas = draw_single_label_accurate(canvas, new_number, pts)

        # 4. 清理文件名并处理重名逻辑
        # 提取干净的基础名称
        safe_base_name = "".join([c for c in str(new_number) if c.isalnum() or c in ('-', '_')]).strip()
        
        # 判断名字是否已经存在过
        if safe_base_name in name_counter:
            name_counter[safe_base_name] += 1
            # 如果存在，就加上 _1, _2 这样的后缀
            safe_filename = f"{safe_base_name}_{name_counter[safe_base_name]}"
        else:
            name_counter[safe_base_name] = 0
            # 第一次出现，不加后缀
            safe_filename = safe_base_name

        save_path = os.path.join(save_dir, f"{safe_filename}.jpg")
        
        cv2.imwrite(save_path, canvas)
        print(f"  -> 已保存: {save_path}")

    print(f"[{image_name}] 处理完成！结果存放在: {save_dir}\n")

# --- 使用示例 ---
if __name__ == "__main__":
    img_file = "/mnt/sda/zhushihao/learning/peidian/test/10kV龙联线(707)-逆风潭支线/#5/#5__DJI_0274_T.JPG"   
    json_file = "/mnt/sda/zhushihao/learning/peidian/test/10kV龙联线(707)-逆风潭支线/#5/#5__DJI_0274_T_overheating.json" 
    generate_single_device_images(img_file, json_file)
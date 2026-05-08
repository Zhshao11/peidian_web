import os
import json
import random
from PIL import Image, ImageDraw, ImageFont

def random_color(seed=None):
    if seed is not None:
        random.seed(seed)
    return tuple([random.randint(0, 255) for _ in range(3)])

def visualize_and_save_labelme(image_path, json_path, save_path, font_path="/mnt/sda/zhushihao/learning/tooools/simhei.ttf"):
    # 检查图片是否存在
    if not os.path.exists(image_path):
        return
    
    image = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(image)

    # 适配图像大小的参数
    w, h = image.size
    font_size = max(20, h // 40)
    # 动态计算点的大小（半径），大图点大，小图点小
    point_radius = 1
    
    try:
        font = ImageFont.truetype(font_path, font_size)
    except:
        font = ImageFont.load_default()

    # 读取 JSON 标签
    if not os.path.exists(json_path):
        print(f"标签文件不存在: {json_path}")
        return
        
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # for idx, shape in enumerate(data.get('results', [])):
    #     label = shape['label']
    #     points = shape['boundary_point']
    for idx, shape in enumerate(data.get('shapes', [])):
        label = shape['label']
        points = shape['points']
        
        # 每一个 shape 分配一个唯一的颜色
        color = random_color(seed=hash(label) % 1000 + idx)

        if len(points) > 0:
            # 1. 遍历 points 里的每一个点进行打点上色
            for pt in points:
                x, y = int(pt[0]), int(pt[1])
                # 画一个小圆点 (left, top, right, bottom)
                draw.ellipse([x - point_radius, y - point_radius, 
                              x + point_radius, y + point_radius], 
                             fill=color, outline=color)

            # 2. 绘制标签文本（放在第一个点的位置）
            number = str(shape.get('number', label))
            text_pos = (int(points[0][0]), int(points[0][1]))
            draw.text(text_pos, number, font=font, fill=(255, 255, 255))

    # 保存结果
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    image.save(save_path)
    print(f"保存完成: {save_path}")

# --- 下面保持你原来的遍历逻辑 ---
save_root_path = '/mnt/sda/zhushihao/learning/peidian/配电福建测试/vis/'
image_root_dir = "/mnt/sda/zhushihao/learning/peidian/配电福建测试/defect_1"

for subdir, _, files in os.walk(image_root_dir):
    if subdir == save_root_path.rstrip('/'): # 避免扫描到输出目录
        continue
        
    for file in files:
        if file.lower().endswith(('.jpg', '.png', '.jpeg', '.jpg')):
            base_name = os.path.splitext(file)[0]
            # 根据你的需求匹配对应的 JSON 后缀
            json_filename = base_name + '.json'
            json_path = os.path.join(subdir, json_filename)
            file_path = os.path.join(subdir, file)
            save_path = os.path.join(save_root_path, base_name + ".jpg")
            
            if os.path.exists(json_path):
                try:
                    visualize_and_save_labelme(file_path, json_path, save_path)
                except Exception as e:
                    print(f"处理文件 {file_path} 时出错: {e}")
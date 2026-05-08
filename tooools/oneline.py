import pandas as pd
import cv2
import json
import os
import numpy as np
from PIL import ImageFont, ImageDraw, Image
import hashlib

# ===================== 基础设置（按需修改路径） =====================
root_folder = '/mnt/sda/zhushihao/learning/peidian/配电图片homo'
excel_root_path = '/mnt/sda/zhushihao/learning/peidian/配电图片homo/设备编号汇总最终结果_添加过热'
image_root_folder = root_folder
json_root_folder = root_folder
output_folder = '/mnt/sda/zhushihao/learning/peidian/配电图片homo'
font_path = '/mnt/sda/zhushihao/learning/tooools/simhei.ttf'  # 请确认存在
FONT_SIZE = 20  # 可调：数字越小越快，越不占空间

os.makedirs(output_folder, exist_ok=True)

# ===================== 缓存结构 =====================
image_cache = {}        # path -> BGR ndarray
json_cache = {}         # path -> parsed json
json_shapes_cache = {}  # path -> list of shapes: {"dev":str, "pts":np.array, "center":(x,y), "xmin","xmax","ymin","ymax"}

color_cache = {}        # dev_id -> BGR tuple
def resize_to_same_height(img1, img2):
    """
    让两张图高度一致（按比例缩放），同时兼容 PIL.Image 和 numpy.ndarray(OpenCV)。
    返回两个 numpy.ndarray 图像。
    """
    # 若为 PIL 图像，先转换为 numpy
    if hasattr(img1, "height"):
        img1 = np.array(img1)
    if hasattr(img2, "height"):
        img2 = np.array(img2)

    h1, w1 = img1.shape[:2]
    h2, w2 = img2.shape[:2]

    if h1 == h2:
        return img1, img2

    target_h = max(h1, h2)

    new_w1 = int(w1 * (target_h / h1))
    new_w2 = int(w2 * (target_h / h2))

    img1_resized = cv2.resize(img1, (new_w1, target_h))
    img2_resized = cv2.resize(img2, (new_w2, target_h))

    return img1_resized, img2_resized

# ===================== 工具函数 =====================
def hash_color(s):
    """稳定生成 BGR 颜色（支持任意字符串）"""
    if s in color_cache:
        return color_cache[s]
    h = int(hashlib.md5(s.encode('utf-8')).hexdigest()[0:6], 16)
    b = int(h & 0xFF)
    g = int((h >> 8) & 0xFF)
    r = int((h >> 16) & 0xFF)
    color_cache[s] = (int(b), int(g), int(r))
    return color_cache[s]

def load_image_with_extensions_cached(folder, filename_base, extensions=['.jpg', '.JPG', '.jpeg', '.png']):
    for ext in extensions:
        path = os.path.join(folder, filename_base + ext)
        if os.path.isfile(path):
            if path in image_cache:
                return image_cache[path], path
            img = cv2.imread(path)
            if img is not None:
                image_cache[path] = img
                return img, path
    return None, None

def load_json_cached(json_path):
    """加载 JSON 并预处理 shapes，缓存结果"""
    if json_path in json_cache:
        return json_cache[json_path]
    if not os.path.isfile(json_path):
        return None
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"[JSON 解析失败] {json_path}: {e}")
        return None

    shapes_info = []
    for item in data.get("shapes", []):
        dev = str(item.get("new_number"))
        pts = item.get("points", [])
        if not pts:
            continue
        pts_np = np.array(pts, dtype=np.float32)
        xmin = float(np.min(pts_np[:,0]))
        xmax = float(np.max(pts_np[:,0]))
        ymin = float(np.min(pts_np[:,1]))
        ymax = float(np.max(pts_np[:,1]))
        cx = int(pts_np[:,0].mean())
        cy = int(pts_np[:,1].mean())
        shapes_info.append({
            "dev": dev,
            "pts": pts_np,         # 原始坐标，相对于各自图像
            "center": (cx, cy),
            "xmin": xmin, "xmax": xmax, "ymin": ymin, "ymax": ymax
        })

    json_cache[json_path] = data
    json_shapes_cache[json_path] = shapes_info
    return data

# 批量文字绘制：一次转换，多次画文字（提高速度）
def draw_labels_on_image_batched(bgr_img, labels, font_path=font_path, font_size=FONT_SIZE):
    """
    bgr_img: OpenCV BGR ndarray
    labels: list of dict {text:str, pos:(x,y), text_color:(b,g,r), bg_color:(r,g,b,a) or (b,g,r,a)}
    返回绘好文字的 BGR ndarray
    """
    if not labels:
        return bgr_img

    # Convert BGR -> RGB PIL image with alpha
    img_rgb = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2RGB)
    img_pil = Image.fromarray(img_rgb).convert("RGBA")

    overlay = Image.new("RGBA", img_pil.size, (255,255,255,0))
    draw = ImageDraw.Draw(overlay)
    try:
        font = ImageFont.truetype(font_path, font_size)
    except Exception:
        font = ImageFont.load_default()

    for it in labels:
        text = str(it["text"])
        x, y = int(it["pos"][0]), int(it["pos"][1])
        text_color = it.get("text_color", (255,255,255))  # BGR
        bg_color = it.get("bg_color", (0,0,0,160))       # RGBA or BGRA but we'll convert

        # compute bbox using textbbox
        bbox = draw.textbbox((x, y), text, font=font)
        tw = bbox[2] - bbox[0]; th = bbox[3] - bbox[1]
        # draw semi-transparent rectangle
        # bg_color input might be BGR(A) but pillow expects RGBA
        if len(bg_color) == 4:
            bg_rgba = (bg_color[2], bg_color[1], bg_color[0], bg_color[3])
        else:
            bg_rgba = (bg_color[2], bg_color[1], bg_color[0], 160)
        draw.rectangle([x-4, y-4, x+tw+4, y+th+4], fill=bg_rgba)
        # draw text (convert BGR -> RGB)
        draw.text((x, y), text, font=font, fill=(text_color[2], text_color[1], text_color[0]))

    combined = Image.alpha_composite(img_pil, overlay).convert("RGB")
    result_bgr = cv2.cvtColor(np.array(combined), cv2.COLOR_RGB2BGR)
    return result_bgr
def color_rule(val):
        # 如果是“正常”，背景给绿色；否则（过热/异常/未匹配）给红色
            color = (0,255,0) if val == '正常' else (0,0,255)
            return color
# ===================== 主循环 =====================
for subdir in os.listdir(root_folder):
    output_folder = '/mnt/sda/zhushihao/learning/peidian/配电图片homo/vis'
    name = '/' + subdir
    excel_path = excel_root_path +'/Result_'+ subdir + '.xlsx'
    image_folder = image_root_folder + name
    json_folder = json_root_folder + name
    output_folder = output_folder+name
    os.makedirs(output_folder, exist_ok=True)
    if not os.path.isfile(excel_path):
        print(f"[跳过] 找不到 Excel: {excel_path}")
        continue

    try:
        df = pd.read_excel(excel_path)
    except Exception as e:
        print(f"[读取 Excel 失败] {excel_path}: {e}")
        continue

    # 预缓存当前 json 文件夹下的 JSON（加速）
    if os.path.isdir(json_folder):
        for fname in os.listdir(json_folder):
            if fname.lower().endswith('.json'):
                load_json_cached(os.path.join(json_folder, fname))

    for idx, row in df.iterrows():
        file1 = str(row['文件名'])
        file2 = str(row['来源图片'])
        if file1 == file2:
            continue
        dev_id = str(row['设备去重后ID(匹配点数最多)'])
        overheating_result =  '正常' if str(row['过热结果']) == '正常' else '过热'
        # dev_id = dev_id+overheating_result
        
        line_color = color_rule(overheating_result)
        

        out_name = f"{file1}_to_{file2}.jpg"
        out_path = os.path.join(output_folder,out_name)
        img1, p1 = load_image_with_extensions_cached(image_folder, file1)
        img2, p2 = load_image_with_extensions_cached(image_folder, file2)
        if img1 is None or img2 is None:
            print(f"[跳过] 图像无法读取: {file1} 或 {file2}")
            continue

        # 统一高度并拼接
        img1_resized, img2_resized = resize_to_same_height(img1, img2)
        offset_x = img1_resized.shape[1]
        w_left, h_left = img1_resized.shape[1], img1_resized.shape[0]
        w_right, h_right = img2_resized.shape[1], img2_resized.shape[0]
        # ========== 读 JSON（缓存） ==========
        json1_path = os.path.join(json_folder, file1 + ".json")
        json2_path = os.path.join(json_folder, file2 + ".json")
        data1 = load_json_cached(json1_path)
        data2 = load_json_cached(json2_path)
        if data1 is None or data2 is None:
            print(f"[跳过] JSON 缺失: {json1_path} 或 {json2_path}")
            continue

        shapes1 = json_shapes_cache.get(json1_path, [])
        shapes2 = json_shapes_cache.get(json2_path, [])
        if os.path.exists(out_path):
            concat = cv2.imread(out_path)
        else:
        # ========== 读图（缓存） ==========
            
            concat = cv2.hconcat([img1_resized, img2_resized])
            h_concat, w_concat = concat.shape[:2]
            # ========== 着色（仅当 polygon 完全在对应图像范围内才处理） ==========
            # 左图 shapes
            # for s in shapes1:
            #     # check fully inside left image
            #     if s["xmin"] < 0 or s["ymin"] < 0 or s["xmax"] >= w_left or s["ymax"] >= h_left:
            #         continue  # 部分或全部越界 -> 跳过
            #     dev = s["dev"]
            #     color = hash_color(dev)
            #     pts_shift = np.array([[int(x), int(y)] for x, y in s["pts"]], dtype=np.int32)
            #     cv2.fillPoly(concat, [pts_shift], color)

            # # 右图 shapes (加 offset_x)
            # for s in shapes2:
            #     if s["xmin"] < 0 or s["ymin"] < 0 or s["xmax"] >= w_right or s["ymax"] >= h_right:
            #         continue
            #     dev = s["dev"]
            #     color = hash_color(dev)
            #     pts_shift = np.array([[int(x + offset_x), int(y)] for x, y in s["pts"]], dtype=np.int32)
            #     cv2.fillPoly(concat, [pts_shift], color)
            # 左图 shapes
        for s in shapes1:
            # check fully inside left image
            if s["xmin"] < 0 or s["ymin"] < 0 or s["xmax"] >= w_left or s["ymax"] >= h_left:
                continue  
            display_text = s["dev"]
            color = hash_color(display_text)
            pts_shift = np.array([[int(x), int(y)] for x, y in s["pts"]], dtype=np.int32)
            if str(s["dev"]) == dev_id:
                display_text += f"({overheating_result})"
            
            # 修改处：fillPoly -> polylines
            # isClosed=True 表示闭合起点和终点，thickness=2 是线条粗细
            cv2.polylines(concat, [pts_shift], isClosed=True, color=color, thickness=2)

        # 右图 shapes (加 offset_x)
        for s in shapes2:
            if s["xmin"] < 0 or s["ymin"] < 0 or s["xmax"] >= w_right or s["ymax"] >= h_right:
                continue
            display_text = s["dev"]
            color = hash_color(display_text)
            pts_shift = np.array([[int(x + offset_x), int(y)] for x, y in s["pts"]], dtype=np.int32)
            if str(s["dev"]) == dev_id:
                display_text += f"({overheating_result})"
            # 修改处：fillPoly -> polylines
            cv2.polylines(concat, [pts_shift], isClosed=True, color=color, thickness=2)

        # ========== 高亮当前 dev_id（仅当 polygon 完全在图像内） ==========
        # highlighted1 = [s for s in shapes1 if str(s["dev"]) == str(dev_id) and
        #                  not (s["xmin"] < 0 or s["ymin"] < 0 or s["xmax"] >= w_left or s["ymax"] >= h_left)]
        # highlighted2 = [s for s in shapes2 if str(s["dev"]) == str(dev_id) and
        #                  not (s["xmin"] < 0 or s["ymin"] < 0 or s["xmax"] >= w_right or s["ymax"] >= h_right)]

        # for s in highlighted1:
        #     pts_shift = np.array([[int(x), int(y)] for x, y in s["pts"]], dtype=np.int32)
        #     cv2.fillPoly(concat, [pts_shift], (200,150,150))

        # for s in highlighted2:
        #     pts_shift = np.array([[int(x + offset_x), int(y)] for x, y in s["pts"]], dtype=np.int32)
        #     cv2.fillPoly(concat, [pts_shift], (150,180,255))
        # ========== 高亮当前 dev_id（仅当 polygon 完全在图像内） ==========
        highlighted1 = [s for s in shapes1 if str(s["dev"]) == str(dev_id) and
                         not (s["xmin"] < 0 or s["ymin"] < 0 or s["xmax"] >= w_left or s["ymax"] >= h_left)]
        highlighted2 = [s for s in shapes2 if str(s["dev"]) == str(dev_id) and
                         not (s["xmin"] < 0 or s["ymin"] < 0 or s["xmax"] >= w_right or s["ymax"] >= h_right)]

        # 【修改点 1】左图高亮：改为画粗轮廓
        for s in highlighted1:
            pts_shift = np.array([[int(x), int(y)] for x, y in s["pts"]], dtype=np.int32)
            # cv2.fillPoly(concat, [pts_shift], (200,150,150)) # 原代码
            # 改为 polylines，线宽设为 4 以突出显示
            cv2.polylines(concat, [pts_shift], isClosed=True, color=(200,150,150), thickness=4)

        # 【修改点 2】右图高亮：改为画粗轮廓
        for s in highlighted2:
            pts_shift = np.array([[int(x + offset_x), int(y)] for x, y in s["pts"]], dtype=np.int32)
            # cv2.fillPoly(concat, [pts_shift], (150,180,255)) # 原代码
            # 改为 polylines，线宽设为 4 以突出显示
            cv2.polylines(concat, [pts_shift], isClosed=True, color=(150,180,255), thickness=4)

        # ========== 中心点与连线（仅在两侧中心点存在并且对应 polygon 未越界时连线） ==========
        c1 = None; c2 = None
        if highlighted1:
            c1 = highlighted1[0]["center"]
        if highlighted2:
            c2 = highlighted2[0]["center"]

        if c1 is not None:
            cv2.circle(concat, (int(c1[0]), int(c1[1])), 8, (0,0,255), -1)
        if c2 is not None:
            cv2.circle(concat, (int(c2[0] + offset_x), int(c2[1])), 8, (255,0,0), -1)
        if c1 is not None and c2 is not None:
            cv2.line(concat, (int(c1[0]), int(c1[1])), (int(c2[0] + offset_x), int(c2[1])), line_color, 6)
    # ========== 批量准备标签（只为完全可见的 polygon 标注） ==========
        labels = []
        for s in shapes1:
            if s["xmin"] < 0 or s["ymin"] < 0 or s["xmax"] >= w_left or s["ymax"] >= h_left:
                continue
            cx, cy = s["center"]
            pos = (int(cx) + 6, int(cy) - 6)
            labels.append({"text": display_text, "pos": pos, "text_color": (255,255,255), "bg_color": (0,0,0,160)})

        for s in shapes2:
            if s["xmin"] < 0 or s["ymin"] < 0 or s["xmax"] >= w_right or s["ymax"] >= h_right:
                continue
            cx, cy = s["center"]
            pos = (int(cx + offset_x) + 6, int(cy) - 6)
            labels.append({"text": display_text, "pos": pos, "text_color": (255,255,255), "bg_color": (0,0,0,160)})

        concat = draw_labels_on_image_batched(concat, labels, font_path=font_path, font_size=FONT_SIZE)

        
        # ========== 保存 ==========
        cv2.imwrite(out_path, concat)
        print("保存：", out_path+out_name)

print("全部完成。")

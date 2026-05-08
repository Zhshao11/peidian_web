import pandas as pd
import cv2
import json
import os
import numpy as np
from PIL import ImageFont, ImageDraw, Image
import hashlib

# ===================== 基础设置 =====================

font_path = '/mnt/sda/zhushihao/learning/tooools/simhei.ttf'
FONT_SIZE = 20

# ===================== 缓存结构 =====================
image_cache = {}        
json_cache = {}         
json_shapes_cache = {}  
color_cache = {}        

# ===================== 工具函数 =====================
def resize_to_same_height(img1, img2):
    """让两张图高度一致（按比例缩放）"""
    h1, w1 = img1.shape[:2]
    h2, w2 = img2.shape[:2]
    if h1 == h2: return img1, img2
    target_h = max(h1, h2)
    new_w1 = int(w1 * (target_h / h1))
    new_w2 = int(w2 * (target_h / h2))
    return cv2.resize(img1, (new_w1, target_h)), cv2.resize(img2, (new_w2, target_h))

def hash_color(s):
    """稳定生成 BGR 颜色"""
    if s in color_cache: return color_cache[s]
    h = int(hashlib.md5(s.encode('utf-8')).hexdigest()[0:6], 16)
    color_cache[s] = (int(h & 0xFF), int((h >> 8) & 0xFF), int((h >> 16) & 0xFF))
    return color_cache[s]

def get_status_color(val):
    """状态颜色规则：正常=绿，其他=红"""
    return (0, 255, 0) if val == '正常' else (0, 0, 255)

def load_image_cached(folder, filename_base):
    """尝试加载图片"""
    if filename_base.endswith('_overheating'):
        # '_overheating' 长度是 12，所以去掉最后 12 个字符
        filename_base = filename_base[:-12]
    for ext in ['.jpg', '.JPG', '.jpeg', '.png']:
        path = os.path.join(folder, filename_base + ext)
        if os.path.isfile(path):
            if path in image_cache: return image_cache[path], path
            img = cv2.imread(path)
            if img is not None:
                image_cache[path] = img
                return img, path
    return None, None

def load_json_cached(json_path):
    """加载并解析 JSON"""
    if json_path in json_shapes_cache: return json_shapes_cache[json_path]
    if not os.path.isfile(json_path): return []
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except:
        return []

    shapes_info = []
    for item in data.get("shapes", []):
        pts = item.get("points", [])
        if not pts: continue
        pts_np = np.array(pts, dtype=np.int32) # 直接转int方便画图
        cx = int(pts_np[:,0].mean())
        cy = int(pts_np[:,1].mean())
        shapes_info.append({
            "dev": str(item.get("new_number")),
            "pts": pts_np,
            "center": (cx, cy),
            "xmin": pts_np[:,0].min(), "xmax": pts_np[:,0].max(),
            "ymin": pts_np[:,1].min(), "ymax": pts_np[:,1].max()
        })
    json_shapes_cache[json_path] = shapes_info
    return shapes_info

def draw_labels_batched(bgr_img, labels):
    """批量绘制中文标签"""
    if not labels: return bgr_img
    img_pil = Image.fromarray(cv2.cvtColor(bgr_img, cv2.COLOR_BGR2RGB)).convert("RGBA")
    overlay = Image.new("RGBA", img_pil.size, (255,255,255,0))
    draw = ImageDraw.Draw(overlay)
    try: font = ImageFont.truetype(font_path, FONT_SIZE)
    except: font = ImageFont.load_default()

    for item in labels:
        text, (x, y) = item["text"], item["pos"]
        bbox = draw.textbbox((x, y), text, font=font)
        # 背景框：半透明黑
        draw.rectangle([x-2, y-2, bbox[2]+2, bbox[3]+2], fill=(0,0,0,160))
        # 文字：白色
        draw.text((x, y), text, font=font, fill=(255,255,255))

    return cv2.cvtColor(np.array(Image.alpha_composite(img_pil, overlay).convert("RGB")), cv2.COLOR_RGB2BGR)
# def draw_labels_batched(bgr_img, labels):
#     """批量绘制中文标签（带防重叠逻辑）"""
#     if not labels: return bgr_img
    
#     # 转换为 PIL 图像
#     img_pil = Image.fromarray(cv2.cvtColor(bgr_img, cv2.COLOR_BGR2RGB)).convert("RGBA")
#     overlay = Image.new("RGBA", img_pil.size, (255, 255, 255, 0))
#     draw = ImageDraw.Draw(overlay)
    
#     try:
#         font = ImageFont.truetype(font_path, FONT_SIZE)
#     except:
#         font = ImageFont.load_default()

#     used_bboxes = []  # 记录已经占用的区域 [x1, y1, x2, y2]
#     padding = 2       # 标签之间的额外间距

#     for item in labels:
#         text, (orig_x, orig_y) = item["text"], item["pos"]
        
#         # 初始计算 bbox
#         curr_x, curr_y = orig_x, orig_y
#         temp_bbox = draw.textbbox((curr_x, curr_y), text, font=font)
#         w = temp_bbox[2] - temp_bbox[0]
#         h = temp_bbox[3] - temp_bbox[1]

#         # --- 碰撞检测逻辑 ---
#         # 如果重叠，尝试向上平移，最多尝试 5 次
#         for _ in range(5):
#             new_bbox = [curr_x - 2, curr_y - 2, curr_x + w + 2, curr_y + h + 2]
            
#             overlap = False
#             for used_box in used_bboxes:
#                 # 判断矩形是否相交
#                 if not (new_bbox[2] + padding < used_box[0] or 
#                         new_bbox[0] - padding > used_box[2] or 
#                         new_bbox[3] + padding < used_box[1] or 
#                         new_bbox[1] - padding > used_box[3]):
#                     overlap = True
#                     break
            
#             if overlap:
#                 curr_y -= (h + padding + 4) # 向上跳一个高度
#             else:
#                 break
        
#         # 最终确定的 bbox
#         final_bbox = [curr_x - 2, curr_y - 2, curr_x + w + 2, curr_y + h + 2]
#         used_bboxes.append(final_bbox)

#         # 绘制背景框：半透明黑
#         draw.rectangle(final_bbox, fill=(0, 0, 0, 160))
#         # 绘制文字：白色
#         draw.text((curr_x, curr_y), text, font=font, fill=(255, 255, 255))

#     # 合并图层并转回 BGR
#     combined = Image.alpha_composite(img_pil, overlay).convert("RGB")
#     return cv2.cvtColor(np.array(combined), cv2.COLOR_RGB2BGR)
# ===================== 主逻辑 =====================
def process_folder(root_folder,subdir_name):
    # 路径构造
    excel_root_path = os.path.join(root_folder, "设备编号汇总最终结果_添加过热")
    image_root_folder = root_folder
    json_root_folder = root_folder
    base_output_folder = os.path.join(root_folder, "vis")
    current_excel_path = os.path.join(excel_root_path, f'Result_{subdir_name}.xlsx')
    current_img_dir = os.path.join(image_root_folder, subdir_name)
    current_json_dir = os.path.join(json_root_folder, subdir_name)
    current_out_dir = os.path.join(base_output_folder, subdir_name)
    
    if not os.path.exists(current_excel_path):
        print(f"[跳过] 无Excel: {current_excel_path}")
        return

    os.makedirs(current_out_dir, exist_ok=True)
    
    try:
        df = pd.read_excel(current_excel_path)
    except Exception as e:
        print(f"[错误] 读取Excel失败: {e}")
        return

    # 【核心优化 1】预加载所有JSON
    if os.path.exists(current_json_dir):
        for f in os.listdir(current_json_dir):
            if f.endswith('.json'): load_json_cached(os.path.join(current_json_dir, f))

    # 【核心优化 2】按 (文件名, 来源图片) 分组处理
    # 这样确保每一对图片只处理一次，保证数据隔离，不会在旧图上乱画
    grouped = df.groupby(['文件名', '来源图片'])

    for (file1, file2), group_df in grouped:
        file1, file2 = str(file1), str(file2)
        if file1 == file2: continue

        # 1. 准备画布 (每次都是新的，不做 imread(out_path))
        img1, _ = load_image_cached(current_img_dir, file1)
        img2, _ = load_image_cached(current_img_dir, file2)
        if img1 is None or img2 is None: continue

        img1_resized, img2_resized = resize_to_same_height(img1, img2)
        offset_x = img1_resized.shape[1]
        w_left, h_left = img1_resized.shape[1], img1_resized.shape[0]
        w_right, h_right = img2_resized.shape[1], img2_resized.shape[0]
        
        canvas = cv2.hconcat([img1_resized, img2_resized])
        # 2. 获取两图的 Shapes
        shapes1 = load_json_cached(os.path.join(current_json_dir, file1 + ".json"))
        shapes2 = load_json_cached(os.path.join(current_json_dir, file2 + ".json"))

        # 3. 【Layer 1】绘制所有基础轮廓
        # 左图
        for s in shapes1:
            if s["xmax"] >= w_left or s["ymax"] >= h_left: continue # 越界检查
            cv2.polylines(canvas, [s["pts"]], isClosed=True, color=hash_color(s["dev"]), thickness=2)
        # 右图
        for s in shapes2:
            if s["xmax"] >= w_right or s["ymax"] >= h_right: continue
            pts_shifted = s["pts"] + [offset_x, 0] # 坐标偏移
            cv2.polylines(canvas, [pts_shifted], isClosed=True, color=hash_color(s["dev"]), thickness=2)
        # 4. 【Layer 2】处理业务数据（连线、高亮、状态收集）
        # 用一个字典收集每个设备的状态文本，防止循环覆盖
        # 格式: { "left_dev1": "text", "right_dev1": "text" ... }
        dev_status_map = {} 

        for _, row in group_df.iterrows():
            target_id = str(row['设备去重后ID(匹配点数最多)'])
            raw_result = str(row.get('过热结果', ''))
            status = '正常' if raw_result == '正常' else '过热'
            line_col = get_status_color(status)
            
            # 记录状态文本，供后续标签使用
            status_text = f"({status})"
            
            # 查找目标 Shape
            s1 = next((s for s in shapes1 if s["dev"] == target_id), None)
            s2 = next((s for s in shapes2 if s["dev"] == target_id), None)

            # 绘制高亮和连线
            c1, c2 = None, None
            
            if s1 and not (s1["xmax"] >= w_left or s1["ymax"] >= h_left):
                cv2.polylines(canvas, [s1["pts"]], True, (200, 150, 150), 4)
                c1 = s1["center"]
                dev_status_map[f"L_{target_id}"] = status_text # 标记左图该ID有状态

            if s2 and not (s2["xmax"] >= w_right or s2["ymax"] >= h_right):
                pts_shifted = s2["pts"] + [offset_x, 0]
                cv2.polylines(canvas, [pts_shifted], True, (150, 180, 255), 4)
                c2 = (s2["center"][0] + offset_x, s2["center"][1])
                dev_status_map[f"R_{target_id}"] = status_text # 标记右图该ID有状态

            # 连线
            if c1 and c2:
                cv2.circle(canvas, (int(c1[0]), int(c1[1])), 6, (0, 0, 255), -1)
                cv2.circle(canvas, (int(c2[0]), int(c2[1])), 6, (255, 0, 0), -1)
                cv2.line(canvas, (int(c1[0]), int(c1[1])), (int(c2[0]), int(c2[1])), line_col, 4)
        # 5. 【Layer 3】绘制标签 (统一处理，避免变量作用域问题)
        labels_to_draw = []
        
        # 左图标签
        for s in shapes1:
            if s["xmax"] >= w_left or s["ymax"] >= h_left: continue
            # 检查这个设备是否在 Excel 里有记录
            suffix = dev_status_map.get(f"L_{s['dev']}", "")
            labels_to_draw.append({
                "text": s["dev"] + suffix, 
                "pos": (int(s["center"][0]), int(s["center"][1]))
            })

        # 右图标签
        for s in shapes2:
            if s["xmax"] >= w_right or s["ymax"] >= h_right: continue
            suffix = dev_status_map.get(f"R_{s['dev']}", "")
            labels_to_draw.append({
                "text": s["dev"] + suffix, 
                "pos": (int(s["center"][0] + offset_x), int(s["center"][1]))
            })

        canvas = draw_labels_batched(canvas, labels_to_draw)

        # 6. 保存
        out_name = f"{file1}_to_{file2}.jpg"
        out_path = os.path.join(current_out_dir, out_name)
        cv2.imwrite(out_path, canvas)
        print(f"[保存] {out_path}")

# ===================== 入口 =====================
if __name__ == "__main__":
    folder = "/mnt/sda/zhushihao/learning/peidian/test"  
    # os.walk 会自动递归遍历所有层级
    for root, dirs, files in os.walk(folder):
        for dir_name in dirs:
            # root 是当前所在的父目录，dir_name 是目标文件夹
            root_folder = os.path.join(root, dir_name)
            
            # 注意：output_folder 在循环内动态生成，这里只定义根
            
            dirs = [d for d in os.listdir(root_folder) if os.path.isdir(os.path.join(root_folder, d))]
            print(f"待处理目录数: {len(dirs)}")
            for d in dirs:
                process_folder(root_folder,d)
                
            print("全部完成。")
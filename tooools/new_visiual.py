import os
import json
import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import glob

# ================= 配置区域 =================

# 1. 根目录 (文件夹B)
ROOT_DIR_B = r'/mnt/sda/zhushihao/learning/peidian/配电图片homo'

# 2. Excel 存放的子目录名 (文件夹A)
EXCEL_SUBDIR_NAME = '/mnt/sda/zhushihao/learning/peidian/配电图片homo/设备编号汇总最终结果_添加过热'

# 3. 结果保存路径
OUTPUT_ROOT = r'/mnt/sda/zhushihao/learning/peidian/配电图片homo/Output_Results'

# 4. Excel 列名映射
COL_FILENAME = '文件名'               # 目标图片文件名
COL_DEVICE_ID = '设备ID'              # 目标图片对应的 JSON number
COL_SOURCE_IMG = '来源图片'           # 来源图片文件名
COL_DEDUP_ID = '设备去重后ID(匹配点数最多)' # 来源图对应的 JSON number

# 5. 字体路径 (必须设置)
FONT_PATH = "/mnt/sda/zhushihao/learning/tooools/simhei.ttf" 
FONT_SIZE = 20
GAP_WIDTH = 30 # 两图之间的白色隔断宽度

# ================= 工具函数 =================

def cv2_img_add_text(img, text, left, top, text_color=(255, 0, 0), text_size=20):
    """ 使用 PIL 在 OpenCV 图像上绘制中文 """
    if isinstance(img, np.ndarray):
        img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(FONT_PATH, text_size)
    except:
        font = ImageFont.load_default()
        
    draw.text((left, top), text, fill=text_color, font=font)
    return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

def find_file_path(folder, filename, exts=['.jpg', '.png', '.bmp', '.jpeg']):
    """ 在指定文件夹下寻找文件 """
    path = os.path.join(folder, str(filename))
    if os.path.exists(path): return path
    for ext in exts:
        path = os.path.join(folder, str(filename) + ext)
        if os.path.exists(path): return path
    return None

def get_json_path(image_path):
    if not image_path: return None
    base_name = os.path.splitext(image_path)[0]
    json_path = base_name + '.json'
    return json_path if os.path.exists(json_path) else None

def get_component_data(json_path, target_id):
    """ 解析 JSON 提取部件信息 """
    if not json_path: return None
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        objects = data if isinstance(data, list) else data.get('shapes', [])
        target_id_str = str(target_id).strip()
        if target_id_str.endswith('.0'): target_id_str = target_id_str[:-2]

        for obj in objects:
            obj_num = str(obj.get('number', '')).strip()
            if obj_num == target_id_str:
                points = np.array(obj.get('points', []), np.int32)
                new_number = obj.get('new_number', 'N/A')
                overheat_res = obj.get('overheating_result', '正常') 
                
                cX, cY = 0, 0
                if len(points) > 0:
                    M = cv2.moments(points)
                    if M["m00"] != 0:
                        cX = int(M["m10"] / M["m00"])
                        cY = int(M["m01"] / M["m00"])
                
                return {
                    "points": points,
                    "center": (cX, cY),
                    "new_number": str(new_number),
                    "overheat_status": str(overheat_res)
                }
    except Exception as e:
        print(f"解析JSON异常: {e}")
    return None

def draw_annotation_on_canvas(img, data, offset_x=0, scale_y=1.0, label_prefix="ID"):
    """ 
    在画布上绘制单个部件
    offset_x: X轴偏移量 (用于右侧图片)
    scale_y:  Y轴缩放比例 (用于右侧图片)
    """
    if data is None: return img
    
    # 1. 坐标变换 (复制一份数据以免污染原始数据)
    points = data['points'].copy()
    center = list(data['center'])
    
    # 如果有缩放 (针对右图)
    if scale_y != 1.0:
        # 注意：通常只有Y轴缩放，但为了保持比例，X轴通常也是同比例缩放的
        # 这里假设 img2 是 resize 过的，所以点也要 resize
        points = (points * [scale_y, scale_y]).astype(np.int32) 
        center[0] = int(center[0] * scale_y)
        center[1] = int(center[1] * scale_y)
        
    # 如果有偏移 (针对右图)
    if offset_x > 0:
        points[:, 0] += offset_x
        center[0] += offset_x
        
    # 2. 绘图
    new_num = data['new_number']
    status = data['overheat_status']
    is_overheat = (status != "正常")
    display_status = "过热" if is_overheat else "正常"
    color = (255, 0, 0) if is_overheat else (0, 255, 0)
    
    # 画轮廓
    cv2.polylines(img, [points], isClosed=True, color=color, thickness=2)
    
    # 画文字
    label = f"{label_prefix}:{new_num}|{display_status}"
    img = cv2_img_add_text(img, label, center[0], center[1], color, FONT_SIZE)
    
    return img, tuple(center)

def process_image_pair_group(fname_1, fname_2, group_df, resource_folder, output_folder):
    """ 
    核心逻辑：处理同一对图片下的所有部件行 
    group_df: 包含这对图片所有对应关系的 DataFrame
    """
    try:
        # --- 1. 寻找并读取原始图片 ---
        img1_path = find_file_path(resource_folder, fname_1)
        img2_path = find_file_path(resource_folder, fname_2)
        
        if not img1_path or not img2_path:
            print(f"  [跳过] 图片缺失: {fname_1} 或 {fname_2}")
            return

        img1 = cv2.imread(img1_path)
        img2 = cv2.imread(img2_path)
        if img1 is None or img2 is None: return
        
        json1_path = get_json_path(img1_path)
        json2_path = get_json_path(img2_path)

        # --- 2. 准备画布 (拼接图片) ---
        h1, w1 = img1.shape[:2]
        h2, w2 = img2.shape[:2]
        
        scale = h1 / h2 # 缩放比例
        new_w2 = int(w2 * scale)
        img2_resized = cv2.resize(img2, (new_w2, h1))
        
        white_gap = np.full((h1, GAP_WIDTH, 3), 255, dtype=np.uint8)
        combined_img = np.hstack((img1, white_gap, img2_resized))
        
        # --- 3. 遍历该组下的每一行，叠加绘制 ---
        # 这一步实现了“叠加”：在同一个 combined_img 上反复画
        
        for idx, row in group_df.iterrows():
            id_1 = row[COL_DEVICE_ID]
            id_2 = row[COL_DEDUP_ID]
            
            # 获取数据
            data1 = get_component_data(json1_path, id_1)
            data2 = get_component_data(json2_path, id_2)
            
            pt1_coords = None
            pt2_coords = None
            
            # 绘制左图部件 (无偏移，无缩放)
            if data1:
                combined_img, pt1_coords = draw_annotation_on_canvas(
                    combined_img, data1, offset_x=0, scale_y=1.0, label_prefix="ID"
                )
            
            # 绘制右图部件 (有偏移，有缩放)
            if data2:
                # 缩放比例 scale 既用于 resize 图片，也用于坐标变换
                # X轴偏移 = 图1宽 + 隔断宽
                offset_x_val = w1 + GAP_WIDTH 
                combined_img, pt2_coords = draw_annotation_on_canvas(
                    combined_img, data2, offset_x=offset_x_val, scale_y=scale, label_prefix="SrcID"
                )

            # 连线
            if pt1_coords and pt2_coords:
                cv2.line(combined_img, pt1_coords, pt2_coords, (0, 255, 255), 2)
                cv2.circle(combined_img, pt1_coords, 5, (0, 255, 255), -1)
                cv2.circle(combined_img, pt2_coords, 5, (0, 255, 255), -1)

        # --- 4. 保存最终结果 ---
        name1_clean = os.path.splitext(str(fname_1))[0]
        name2_clean = os.path.splitext(str(fname_2))[0]
        save_name = f"{name1_clean}_{name2_clean}.jpg"
        save_path = os.path.join(output_folder, save_name)
        
        cv2.imwrite(save_path, combined_img)
        print(f"  [完成] {save_name} (包含 {len(group_df)} 组对应关系)")

    except Exception as e:
        print(f"  [错误] 处理图片组 {fname_1}-{fname_2} 失败: {e}")

# ================= 主程序 =================

if __name__ == "__main__":
    excel_dir = os.path.join(ROOT_DIR_B, EXCEL_SUBDIR_NAME)
    
    if not os.path.exists(excel_dir):
        print(f"错误: 找不到路径 {excel_dir}")
        exit()

    excel_files = glob.glob(os.path.join(excel_dir, "*.xlsx"))
    print(f"找到 {len(excel_files)} 个 Excel 任务。")

    for excel_path in excel_files:
        task_name = os.path.splitext(os.path.basename(excel_path))[0]
        print(f"\n>>> 处理任务: {task_name}")
        
        res_folder = os.path.join(ROOT_DIR_B, task_name)
        out_folder = os.path.join(OUTPUT_ROOT, task_name)
        if not os.path.exists(out_folder): os.makedirs(out_folder)
        
        if not os.path.exists(res_folder):
            print(f"  [警告] 资源文件夹不存在: {res_folder}")
            continue
            
        try:
            df = pd.read_excel(excel_path)
            
            # --- 核心修改：按 [文件名, 来源图片] 分组 ---
            # 这样确保同一对图片只处理一次，但会画出所有的部件
            if COL_FILENAME not in df.columns or COL_SOURCE_IMG not in df.columns:
                print("  [错误] 列名不匹配")
                continue
                
            # 将NaN替换为空字符串防止报错，并进行分组
            df[COL_FILENAME] = df[COL_FILENAME].astype(str)
            df[COL_SOURCE_IMG] = df[COL_SOURCE_IMG].astype(str)
            
            grouped = df.groupby([COL_FILENAME, COL_SOURCE_IMG])
            
            print(f"  共发现 {len(grouped)} 对图片组合，开始处理...")
            
            for (fname1, fname2), group_df in grouped:
                base_1 = os.path.splitext(fname1)[0]
                base_2 = os.path.splitext(fname2)[0]
                
                if base_1 == base_2:
                    # 也可以打印一下提示
                    # print(f"  [忽略] 来源图片与目标图片相同: {fname1}")
                    continue
                process_image_pair_group(fname1, fname2, group_df, res_folder, out_folder)
                
        except Exception as e:
            print(f"  [异常] {e}")
            
    print("\n所有处理结束。")
import os
import sys
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))  # 当前脚本所在目录
sys.path.append(project_root)
from LoFTR.demo.demo import read_polygon_from_json,match
# from XoFTR.demo.demo import match

import json
import shutil
import numpy as np
from tqdm import tqdm
from tooools.json2excel import save_new_deviceid,highlight,extract_source
import time
def dedup(folder_root_path,folder_name,matcher,flag):
    folder_path = folder_root_path+folder_name

    runtime_root_path = "/mnt/sda/zhushihao/learning/tooools/runtime/"

    huizong_excel_root_path = folder_root_path+"设备编号初始化/"
    huizong_excel_path = huizong_excel_root_path+folder_name+'.xlsx'
    os.makedirs(os.path.dirname(huizong_excel_path), exist_ok=True)
    quchonghou_excel_root_path = folder_root_path+"设备编号汇总去重后/"
    quchonghou_excel_path = quchonghou_excel_root_path + folder_name +".xlsx"
    os.makedirs(os.path.dirname(quchonghou_excel_path), exist_ok=True)
    source_excel_root_path = folder_root_path+"设备编号汇总_添加来源图片/"
    source_excel_path = source_excel_root_path + folder_name +".xlsx"
    os.makedirs(os.path.dirname(source_excel_path), exist_ok=True)
    highlight_excel_root_path = folder_root_path+"设备编号汇总最终结果/"
    highlight_excel_path = highlight_excel_root_path + folder_name +".xlsx"
    os.makedirs(os.path.dirname(highlight_excel_path), exist_ok=True)
    def check_commonlabel(label0_pth,label1_pth):
        label0 = []
        label1 = []
        with open(label0_pth, 'r', encoding='utf-8') as f:
            data = json.load(f)
            shapes = data.get('shapes', [])
            for shape in shapes:
                label0.append(shape.get('label'))
        with open(label1_pth, 'r', encoding='utf-8') as f:
            data = json.load(f)
            shapes = data.get('shapes', [])
            for shape in shapes:
                label1.append(shape.get('label'))
        common_labels = set(label0) & set(label1)
        return common_labels
    def extract_match_indices(label_pth,mkpts):
        region = read_polygon_from_json(label_pth)
        total_indices = []
        for i in range(len(region)):
            try:
                inside_flags = region[i].contains_points(mkpts)
                mkpts_inside = mkpts[inside_flags]
                # mkpts0_inside 是在 mkpts0 里的子集，我们找出它们在 mkpts0 中的索引
                inside_indices = [np.where((mkpts == pt).all(axis=1))[0][0] for pt in mkpts_inside]
                total_indices.extend(inside_indices)
            except:pass
        return region,total_indices
    # 遍历所有子文件夹
    start_time = time.time()
    for subdir, _, files in os.walk(folder_path):
        # 进入子文件夹内,将图像路径还有标签路径先存在变量里，这里图片名称和标签名称都是一样的，只有后缀不同
        json_paths = []
        image_paths = []
        files_dir = subdir
        for file in files:
            if file.lower().endswith(('.jpg', '.png', '.jpeg')):
                base_name = os.path.splitext(file)[0]
                if base_name.endswith('_vis'):
                    continue
                json_filename = base_name +'_overheating'+ '.json'
                json_path = os.path.join(files_dir, json_filename)
                file_path = os.path.join(files_dir, file)
                image_paths.append(file_path)
                json_paths.append(json_path)
        #开始进行两两匹配
        if len(image_paths)>1:
            for k in range(len(image_paths)-1):
                for j in range(k + 1, len(image_paths)):
                    img0_pth = image_paths[k]
                    img1_pth = image_paths[j]
                    label0_pth = json_paths[k]
                    label1_pth = json_paths[j]
                    #检查标签里是否有同类部件，有才进行匹配
                    common_labels = check_commonlabel(label0_pth,label1_pth)
                    if common_labels:
                        if (flag):
                            mkpts0, mkpts1, mconf = match(img0_pth, img1_pth)#mkpts0,mkpts1里面相同索引的坐标会匹配到一起
                        else:
                            mkpts0, mkpts1, mconf = matcher.match(img0_pth, img1_pth)#mkpts0,mkpts1里面相同索引的坐标会匹配到一起
                        #匹配完后对标注的多边形区域里的匹配结果进行提取索引，因为相同的索引会匹配到一起
                        total_indices = []
                        region0,total_indices0 = extract_match_indices(label0_pth,mkpts0)
                        region1,total_indices1 = extract_match_indices(label1_pth,mkpts1)
                        #保留匹配到一起的索引
                        total_indices = list(set(total_indices0) & set(total_indices1))
                        mkpts1_inside = mkpts1[total_indices]
                        mkpts0_inside = mkpts0[total_indices]

                        #同化设备ID
                        with open(label0_pth, 'r', encoding='utf-8') as f:
                            data0 = json.load(f)
                        with open(label1_pth, 'r', encoding='utf-8') as f:
                            data1 = json.load(f)
                        for index,region in region1.items():
                            contains1 = region.contains_points(mkpts1_inside)
                            indices_inside = np.where(contains1)[0]
                            points_inside = mkpts0_inside[indices_inside]
                            try:
                                if 'change_points' not in data0['shapes'][index]:
                                    data1['shapes'][index]['change_points'] = 0
                                for index1,region00 in region0.items():
                                    contains0 = region00.contains_points(points_inside)
                                    if np.sum(contains0)>data1["shapes"][index]["change_points"]:
                                        
                                        data1["shapes"][index]["new_number"] = data0["shapes"][index1]["new_number"]      
                                        data1["shapes"][index]["change_points"] = int(np.sum(contains0))
                            except:pass

                        # 更新json保存
                        with open(label0_pth,'w',encoding='utf-8') as f:
                            json.dump(data0,f,ensure_ascii=False,indent=4)
                        with open(label1_pth,'w',encoding='utf-8') as f:
                            json.dump(data1,f,ensure_ascii=False,indent=4)
    end_time = time.time()
    duration = end_time - start_time
    runtime_path = runtime_root_path +"full_runtime"+folder_name+".txt"
    os.makedirs(os.path.dirname(runtime_path), exist_ok=True)
    with open(runtime_path,'w') as f:
        f.write(f"程序运行时长：{duration:.2f}秒\n")
    save_new_deviceid(folder_path,huizong_excel_path,quchonghou_excel_path)
    extract_source(quchonghou_excel_path,source_excel_path)
    highlight(source_excel_path,highlight_excel_path)
import os
import json
import shutil
import numpy as np

import os
import json
import shutil
import numpy as np

def dedup_deploy(image_root_dir, json_root_dir, output_root_dir, matcher, flag):
    """
    Args:
        image_root_dir: 图片根目录 (包含 defect1, defect2 等子文件夹)
        json_root_dir:  原始JSON根目录
        output_root_dir: 结果输出根目录
        matcher: 匹配器对象
        flag: 匹配模式
    """
    
    # 定义辅助函数 (保持不变)
    def check_commonlabel(label0_pth, label1_pth):
        label0, label1 = [], []
        try:
            with open(label0_pth, 'r', encoding='utf-8') as f:
                for shape in json.load(f).get('shapes', []):
                    label0.append(shape.get('label'))
            with open(label1_pth, 'r', encoding='utf-8') as f:
                for shape in json.load(f).get('shapes', []):
                    label1.append(shape.get('label'))
            return set(label0) & set(label1)
        except Exception:
            return set()

    def extract_match_indices(label_pth, mkpts):
        # 假设外部有 read_polygon_from_json
        region = read_polygon_from_json(label_pth)
        total_indices = []
        for i in range(len(region)):
            try:
                if region[i].contains_points(mkpts).any(): # 简单优化判断
                    inside_flags = region[i].contains_points(mkpts)
                    mkpts_inside = mkpts[inside_flags]
                    inside_indices = [np.where((mkpts == pt).all(axis=1))[0][0] for pt in mkpts_inside]
                    total_indices.extend(inside_indices)
            except: pass
        return region, total_indices

    # ---------------------------------------------------------
    # 主循环：使用 os.walk 遍历图片根目录下的所有子文件夹
    # ---------------------------------------------------------
    for current_img_dir, _, files in os.walk(image_root_dir):
        
        # 1. 计算相对路径 (例如: "defect1")
        rel_path = os.path.relpath(current_img_dir, image_root_dir)
        
        # 如果是根目录本身，rel_path可能是 "."，处理一下路径
        current_json_dir = os.path.join(json_root_dir, rel_path)
        current_output_dir = os.path.join(output_root_dir, rel_path)

        # 检查对应的 json 目录是否存在，不存在则跳过该文件夹
        if not os.path.exists(current_json_dir):
            continue

        # 2. 准备该子文件夹的输出目录
        if not os.path.exists(current_output_dir):
            os.makedirs(current_output_dir, exist_ok=True)

        print(f"正在处理子文件夹: {rel_path} ...")

        # 3. 收集该文件夹下的有效配对数据
        # process_items 列表存储字典: {'img_path':..., 'json_path':...}
        process_items = []
        
        for filename in files:
            name, ext = os.path.splitext(filename)
            if ext.lower() not in ['.jpg', '.png', '.jpeg', '.bmp']:
                continue
            
            # 构建完整路径
            src_img_path = os.path.join(current_img_dir, filename)
            src_json_path = os.path.join(current_json_dir, name + '.json')
            dst_json_path = os.path.join(current_output_dir, name + '.json')

            # 只有当对应的 JSON 存在时才处理
            if os.path.exists(src_json_path):
                # 【关键】先将原始 JSON 复制到输出目录，后续修改都在输出目录进行
                shutil.copy(src_json_path, dst_json_path)
                
                process_items.append({
                    "name": name,
                    "img_path": src_img_path,
                    "json_path": dst_json_path # 注意：后续逻辑读取和写入都用这个路径
                })

        # 4. 在当前子文件夹内进行两两比对 (O(N^2))
        count = len(process_items)
        if count < 2:
            continue # 少于2张图没法比对，跳过

        for k in range(count - 1):
            for j in range(k + 1, count):
                item0 = process_items[k]
                item1 = process_items[j]

                # 路径别名，方便下面代码复用
                img0_pth = item0['img_path']
                img1_pth = item1['img_path']
                label0_pth = item0['json_path'] # 指向 Output 里的文件
                label1_pth = item1['json_path'] # 指向 Output 里的文件

                # --- 以下是你核心的匹配逻辑 (基本保持不变) ---
                common_labels = check_commonlabel(label0_pth, label1_pth)
                if common_labels:
                    try:
                        if flag:
                            mkpts0, mkpts1, mconf = match(img0_pth, img1_pth)
                        else:
                            mkpts0, mkpts1, mconf = matcher.match(img0_pth, img1_pth)
                        
                        region0, total_indices0 = extract_match_indices(label0_pth, mkpts0)
                        region1, total_indices1 = extract_match_indices(label1_pth, mkpts1)
                        
                        total_indices = list(set(total_indices0) & set(total_indices1))
                        if not total_indices: continue

                        mkpts1_inside = mkpts1[total_indices]
                        mkpts0_inside = mkpts0[total_indices]

                        # 读取 JSON (从 Output 读)
                        with open(label0_pth, 'r', encoding='utf-8') as f: data0 = json.load(f)
                        with open(label1_pth, 'r', encoding='utf-8') as f: data1 = json.load(f)
                        
                        modified = False
                        
                        for index, region in region1.items():
                            contains1 = region.contains_points(mkpts1_inside)
                            indices_inside = np.where(contains1)[0]
                            points_inside = mkpts0_inside[indices_inside]
                            
                            try:
                                if 'change_points' not in data1['shapes'][index]:
                                    data1['shapes'][index]['change_points'] = 0
                                    
                                for index1, region00 in region0.items():
                                    contains0 = region00.contains_points(points_inside)
                                    score = np.sum(contains0)
                                    
                                    if score > data1["shapes"][index]["change_points"]:
                                        if "new_number" in data0["shapes"][index1]:
                                            data1["shapes"][index]["new_number"] = data0["shapes"][index1]["new_number"]      
                                            data1["shapes"][index]["change_points"] = int(score)
                                            modified = True
                            except: pass

                        # 写入 JSON (写回 Output)
                        if modified:
                            with open(label1_pth, 'w', encoding='utf-8') as f:
                                json.dump(data1, f, ensure_ascii=False, indent=4)
                                
                    except Exception as e:
                        print(f"Error matching {item0['name']} & {item1['name']}: {e}")

    print("所有文件夹处理完毕。")
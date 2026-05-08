import os
import sys
import pickle
import faiss
import torch.nn.functional as F
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))  # 当前脚本所在目录
sys.path.append(project_root)
from LoFTR.demo.demo import match,read_polygon_from_json,extract_feature
import json
import shutil
import numpy as np
from tqdm import tqdm
from tooools.json2excel import save_new_deviceid,highlight,extract_source
import time
import sys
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
def dedup_youhua(folder_root_path,folder_name,matcher,FLAG,K):
####
    folder_path = folder_root_path+folder_name
    root_folder = os.path.join(folder_path, "faiss")
    faiss_path = os.path.join(root_folder, "search.faiss")
    pickle_path = os.path.join(root_folder, "search.pkl")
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
    
    # 遍历所有子文件夹
    start_time = time.time()
    if not os.path.exists(pickle_path):
        print(f"跳过：找不到索引文件 {pickle_path}")
        return
    with open(pickle_path, "rb") as f:
        file_list = pickle.load(f)
    for i in range(len(file_list)):
        img0_pth = file_list[i]
        fg = 0
        base_name = os.path.splitext(img0_pth)[0]
        if base_name.endswith('_vis'):
                    continue
        label0_pth = base_name +'_overheating'+ '.json'
        index = faiss.read_index(faiss_path)
        feat_c,feat_f = extract_feature(img0_pth)
        global_vec = F.adaptive_avg_pool2d(feat_f, 1).squeeze().cpu().numpy()
        global_vec = global_vec.astype(np.float32).reshape(1, -1)
        
        D,I = index.search(global_vec,K)
        for j in range(K):
            img1_pth = file_list[I[0][j]]
            if img0_pth == img1_pth:
                print("跳过同一张图片")
            else:
                print(img1_pth)
                base_name1 = os.path.splitext(img1_pth)[0]
                if base_name1.endswith('_vis'):
                    continue
                label1_pth = base_name1 +'_overheating'+ '.json'
                #检查标签里是否有同类部件，有才进行匹配
                common_labels = check_commonlabel(label0_pth,label1_pth)
                flag = (fg % FLAG == 0)
                fg += 1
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
import os
import sys
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))  # 当前脚本所在目录
sys.path.append(project_root)
from LoFTR.demo.demo import match,read_polygon_from_json_jiaxin
import json
import shutil
import numpy as np
from tqdm import tqdm
from tooools.json2excel import save_new_deviceid_jiaxin,highlight,extract_source
import time
# 设置路径
folder_name = sys.argv[2] #换不同的文件夹来进行测试只需要修改folder_name
# folder_root_path = '/mnt/sda/zhushihao/learning/tooools/'  
folder_root_path = sys.argv[1]  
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
        shapes = data.get('results', [])
        for shape in shapes:
            label0.append(shape.get('label'))
    with open(label1_pth, 'r', encoding='utf-8') as f:
        data = json.load(f)
        shapes = data.get('results', [])
        for shape in shapes:
            label1.append(shape.get('label'))
    common_labels = set(label0) & set(label1)
    return common_labels
def extract_match_indices(label_pth,mkpts):
    region = read_polygon_from_json_jiaxin(label_pth)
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
            json_filename = base_name + '.json'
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
                    mkpts0, mkpts1, mconf = match(img0_pth, img1_pth)#mkpts0,mkpts1里面相同索引的坐标会匹配到一起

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
                            if 'change_points' not in data0['results'][index]:
                                data1['results'][index]['change_points'] = 0
                            for index1,region00 in region0.items():
                                contains0 = region00.contains_points(points_inside)
                                if np.sum(contains0)>data1["results"][index]["change_points"]:
                                    
                                    data1["results"][index]["new_number"] = data0["results"][index1]["new_number"]      
                                    data1["results"][index]["change_points"] = int(np.sum(contains0))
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
save_new_deviceid_jiaxin(folder_path,huizong_excel_path,quchonghou_excel_path)
extract_source(quchonghou_excel_path,source_excel_path)
highlight(source_excel_path,highlight_excel_path)


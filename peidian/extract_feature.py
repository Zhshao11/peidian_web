import os
import sys
import torch.nn.functional as F
import faiss
import numpy as np
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))  # 当前脚本所在目录
sys.path.append(project_root)
from LoFTR.demo.demo import extract_feature
import pickle
import time
import sys
import os
import time
import pickle
import faiss
import numpy as np
# 假设 torch.nn.functional as F 和 extract_feature 已经在外部定义

def extract_feature_main(sub_folder):
    # 1. 只需要定义一次特征保存的根目录
    root_folder = os.path.join(sub_folder, "faiss")
    
    # 【核心修复】只创建父目录！不要去 makedirs 具体的文件名
    if not os.path.exists(root_folder):
        print(f"正在创建输出目录: {root_folder}")
        os.makedirs(root_folder, exist_ok=True)
        
    faiss_path = os.path.join(root_folder, "search.faiss")
    pickle_path = os.path.join(root_folder, "search.pkl")
    runtime_path = os.path.join(root_folder, "feature_extract_time.txt")
    
    file_list = []
    global_vec_list = []
    start_time = time.time()
    
    # 2. 遍历提取特征
    for subdir, _, files in os.walk(sub_folder):
        for file in files:
            if file.lower().endswith(('.jpg', '.png', '.jpeg')):
                file_path = os.path.join(subdir, file)
                file_list.append(file_path)
                
                # 提取特征向量
                feat_c, feat_f = extract_feature(file_path)
                global_vec = F.adaptive_avg_pool2d(feat_f, 1).squeeze().cpu().numpy()
                global_vec_list.append(global_vec)

    # 【核心修复】防崩保护：如果一张图片都没找到，直接退出并记录
    if not global_vec_list:
        print(f"警告：在 {sub_folder} 中没有找到任何图片，跳过特征提取。")
        return

    # 3. 数据转换与保存
    all_vectors = np.array(global_vec_list).astype('float32')
    
    # 现在这里绝对安全，因为至少有一张图片，一定是个二维数组 (N, 128)
    d = all_vectors.shape[1] 
    index = faiss.IndexFlatL2(d)
    index.add(all_vectors)

    # 保存文件（此时父目录肯定存在，写入不会报错）
    faiss.write_index(index, faiss_path)
    
    with open(pickle_path, "wb") as f:
        pickle.dump(file_list, f)
        
    print(f"共加入{len(file_list)}张图片的特征向量")
    
    end_time = time.time()
    duration = end_time - start_time
    with open(runtime_path, 'w') as f:
        f.write(f"程序运行时长：{duration:.2f}秒\n")



    #下面是给一个向量然后检索的demo
    # index = faiss.read_index("/mnt/sda/zhushihao/learning/vector_index.faiss")
    # feat_c,feat_f = extract_feature("/mnt/sda/zhushihao/learning/tooools/affine_image1.jpg")
    # global_vec = F.adaptive_avg_pool2d(feat_f, 1).squeeze().cpu().numpy()
    # global_vec = global_vec.astype(np.float32).reshape(1, -1)
    # k = 2
    # D,I = index.search(global_vec,k)
    # print(I)
    # with open("file_list.pkl", "rb") as f:
    #     file_list = pickle.load(f)
    # print(file_list[I[0][0]])
    # print(file_list[I[0][1]])
    # print(D)
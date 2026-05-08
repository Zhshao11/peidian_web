# 用来生成去重数据集（每张图像生成4-8张homo图片作为一个场景集合）
from homo import apply_random_crop_and_resize
import os
import shutil
import re
import random
from tqdm import tqdm
source_folder = '/mnt/sda/zhushihao/learning/peidian/配电图片（复件） copy'#从总数据集抽取出的真实数据文件夹
save_source_folder = '/mnt/sda/zhushihao/learning/peidian/配电图片homo'#生成的目标图像文件夹
image_extensions = ['.jpg']
image_files = [f for f in os.listdir(source_folder)
               if os.path.splitext(f)[1] in image_extensions]
for j,file_name in tqdm(enumerate(image_files),desc="Processing"):
        for i in range(1,random.randint(4,8)):
            # try:
                print(file_name)
                name = os.path.splitext(file_name)[0]
                image_path = source_folder + '/' + name + '.jpg'
                mv_image_path = save_source_folder + '/' + name +'/'+name+ '.jpg'
                json_path = source_folder + '/' + name +'_overheating'+ '.json'
                mv_json_path = save_source_folder + '/' + name +'/'+name+ '.json'
                os.makedirs(os.path.dirname(mv_image_path), exist_ok=True)
                shutil.copy(image_path,mv_image_path)
                shutil.copy(json_path,mv_json_path)
                save_img_path = save_source_folder + '/' + name +'/'+name+'(homo)'+str(i)+ '.jpg'
                save_json_path = save_source_folder + '/' + name +'/'+name+'(homo)'+str(i)+ '.json'
                apply_random_crop_and_resize(image_path, json_path, save_img_path, save_json_path,i)
            # except:
            #     print(file_name)

import os
import subprocess
import time
import sys
from datetime import datetime
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))  # 当前脚本所在目录
sys.path.append(project_root)
sys.path.append('/mnt/sda/zhushihao/learning')
sys.path.insert(0, os.path.dirname(__file__))
# 假设这是你的根目录
root_folder = '/mnt/sda/zhushihao/learning/peidian/mix'
t0 = time.time()
from MINIMA.matcher import RomaMatcher
from peidian.device_dedup_youhua import dedup_youhua
from tooools.jiaxin_label2labelme import batch_process_json
from tooools.count_dedup import count_dedup
from tooools.add_overheating import batch_process_separated_folders
from tooools.oneline_new import process_folder
from peidian.extract_feature import extract_feature_main
matcher = RomaMatcher()
def Dedup_youhua(folder_path):
    for root, dirs, files in os.walk(folder_path):
        dirs[:] = [d for d in dirs if not d.startswith("设备")]
        for dir_name in dirs:
    # 这个代码是运行不优化时间的脚本（全匹配），先编号，再去重
            dedup_youhua(folder_path+'/',dir_name,matcher,FLAG=2,K=6)#稠密和半稠密55开
def setNumber(folder_path):
    fg = 0
    for root, dirs, files in os.walk(folder_path):
        dirs[:] = [d for d in dirs if not d.startswith("设备")]
        for dir_name in dirs:
    # 这个代码是运行不优化时间的脚本（全匹配），先编号，再去重
            subprocess.run(['python', '/mnt/sda/zhushihao/learning/tooools/set_number_jiaxin.py', folder_path+'/','/'+dir_name,'/'+dir_name])
def extract_Feature(folder_path):
    fg = 0
    for root, dirs, files in os.walk(folder_path):
        dirs[:] = [d for d in dirs if not d.startswith("设备") and d != "faiss"]
        for dir_name in dirs:
            full_path = os.path.join(root, dir_name)
    # 这个代码是运行不优化时间的脚本（全匹配），先编号，再去重
            extract_feature_main(full_path)
# 遍历根目录下的所有内容
for item in os.listdir(root_folder):
    # 拼接成完整的绝对路径
    full_path = os.path.join(root_folder, item)
    # 判断这个路径是不是一个文件夹
    if os.path.isdir(full_path):
        setNumber(full_path)
print("编号完成！")
for root, dirs, files in os.walk(root_folder):
        for dir_name in dirs:
            # root 是当前所在的父目录，dir_name 是目标文件夹
            input_dir = os.path.join(root, dir_name)
            
            print(f"准备处理: {input_dir}")
            batch_process_json(input_dir, input_dir)
print("标签格式转换完成！")
for item in os.listdir(root_folder):
    # 拼接成完整的绝对路径
    full_path = os.path.join(root_folder, item)
    if os.path.isdir(full_path):
        extract_Feature(full_path)
print("特征提取完成！")
for item in os.listdir(root_folder):
    # 拼接成完整的绝对路径
    log_path = os.path.join(root_folder, "process_log.txt")
    full_path = os.path.join(root_folder, item)
    if os.path.isdir(full_path):
        Dedup_youhua(full_path)
        with open(log_path, "a", encoding="utf-8") as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] 已完成处理目录: {full_path}\n")
print("所有子文件夹处理完毕！")
count_dedup(root_folder)
print("去重统计完成！")
TARGET_FOLDER_NAME = "设备编号汇总最终结果_添加过热"
for root, dirs, files in os.walk(root_folder):
    # 【核心修复】这行代码会原地修改 dirs 列表，防止 os.walk 进入这些文件夹
    # 排除掉生成的输出文件夹，以及你之前提到的“设备”开头文件夹
    dirs[:] = [d for d in dirs if d != TARGET_FOLDER_NAME and not d.startswith("设备")]
    
    for dir_name in dirs:
        input_dir = os.path.join(root, dir_name)
        
        # 即使在这里定义了路径，os.walk 也会因为上面的过滤而不再进入它
        output_path = os.path.join(input_dir, TARGET_FOLDER_NAME)
        
        print(f"准备处理: {input_dir}")
        
        config = {
            "excel_root": os.path.join(input_dir, "设备编号汇总最终结果"),
            "json_root": input_dir,
            "output_root": output_path
        }

        batch_process_separated_folders(**config)
print("过热结果添加完成！")
print("总运行时间：",time.time()-t0)
for root, dirs, files in os.walk(root_folder):
        for dir_name in dirs:
            # root 是当前所在的父目录，dir_name 是目标文件夹
            root_subfolder = os.path.join(root, dir_name)
            # 注意：output_folder 在循环内动态生成，这里只定义根
            base_output_folder = os.path.join(root_subfolder, "vis")
            dirs = [d for d in os.listdir(root_subfolder) if os.path.isdir(os.path.join(root_subfolder, d))]
            print(f"待处理目录数: {len(dirs)}")
            
            for d in dirs:
                process_folder(root_subfolder,d)
print("可视化完成！")
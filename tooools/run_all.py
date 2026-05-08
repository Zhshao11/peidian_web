import subprocess
import os
import time
import sys
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))  # 当前脚本所在目录
sys.path.append(project_root)
root_folder = '/mnt/sda/zhushihao/learning/peidian/配电图片homo_37/'
t0 = time.time()
from MINIMA.matcher import RomaMatcher
from peidian.device_dedup import dedup
matcher = RomaMatcher()
fg = 0
for root, dirs, files in os.walk(root_folder):
    dirs[:] = [d for d in dirs if not d.startswith("设备")]
    for dir_name in dirs:
# 这个代码是运行不优化时间的脚本（全匹配），先编号，再去重
        subprocess.run(['python', '/mnt/sda/zhushihao/learning/tooools/set_number.py', root_folder,dir_name])
        flag = (fg % 3 == 0)
        dedup(root_folder,dir_name,matcher,flag)
        fg += 1
print("去重运行时间：",time.time()-t0)
# 保存去重结果图片
# subprocess.run(['python', '/mnt/sda/zhushihao/learning/tooools/visual.py'])
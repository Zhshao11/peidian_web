import subprocess
# 这个代码是运行优化时间的脚本，先编号，再生成向量库，再根据topk去重
folder_name = "test_pair copy 62_setnumber"#文件夹名称
k = 5#选出数据集里前10个最相似的图片
#设备编号初始化
subprocess.run(['python', '/mnt/sda/zhushihao/learning/tooools/set_number.py', folder_name])
# 生成检索向量库用于优化匹配时间
# subprocess.run(['python', '/mnt/sda/zhushihao/learning/peidian/extract_feature.py', folder_name])
# # 根据topk进行去重，并自动生成报表
# subprocess.run(['python', '/mnt/sda/zhushihao/learning/peidian/device_dedup_youhua.py', folder_name,str(k)])

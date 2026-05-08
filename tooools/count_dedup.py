import pandas as pd
import os
# 读取 Excel 文件（修改为你的实际路径）
# excel_path = '/mnt/sda/zhushihao/learning/tooools/dedup_excel/设备编号汇总最终结果test_dedup/143.xlsx'
# root_folder = '/mnt/sda/zhushihao/learning/peidian/20260313/10kV码头线F6-油麻园支线/设备编号汇总最终结果'
# origin_dedupcount = 0
# origin_id = 0
# files_count = 0
# unique_ids = 0
# total_count = 0
# dedupcount = 0
# text = 0
# exclude_keywords = ['电缆终端头', '并沟线夹', 'C型线夹', '安普线夹']
# for root, dirs, files in os.walk(root_folder):
# # 读取所有 sheet 的第一个（如果你知道 sheet 名可以指定 sheet_name）
#     for file in files:
#         excel_path = os.path.join(root, file)  # 假设只处理第一个文件
#         df = pd.read_excel(excel_path)
#         # df2 = pd.read_excel()
#         # 设置列名（根据你实际 Excel 文件的列标题）
#         devicename_col = '设备ID'
#         filename_col = '文件名'
#         device_id_col = '设备去重后ID(匹配点数最多)'
#         mask = ~df[devicename_col].astype(str).str.contains('|'.join(exclude_keywords))
#         mask = ~df[devicename_col].astype(str).str.contains('|'.join(exclude_keywords))
#         # 在不包含关键词的基础上统计非空值数量
#         filename_count = df.loc[mask, devicename_col].dropna().shape[0]
#         # 2. 统计文件名中出现次数最多的文件名的出现次数
#         # 统计所有关键词出现的总次数
#         if df.loc[mask, filename_col].shape[0] > 0:  
#             max_filename_dup_count = df.loc[mask, filename_col].value_counts().max()
#         else:
#             max_filename_dup_count = 0  # 或者 np.nan，看你需求
#         # # 3. 统计设备 ID 列中不同名称（非空）的数量
#         # unique_device_ids = df[device_id_col].dropna().nunique()
#         # 2. 统计（排除后）device_id_col 中不同的非空名称数量
#         unique_device_ids = df.loc[mask, device_id_col].dropna().nunique()


#         origin_id += max_filename_dup_count #这是非重复部件数
#         unique_ids += unique_device_ids #这是去重后部件总数
#         files_count += filename_count #这是去重前部件总数
#         # dedupcount += dedup
        
#         # 保存为新的 Excel 文件（不覆盖原始文件）
#         # df.to_excel(excel_path, index=True)

# # dedup = (2264-868)/(4812-868)
# dedup = (unique_ids-origin_id)/(files_count-origin_id)
# # # # 输出结果
# # print(f'去重前重复率:{origin_dedupcount/num}')
# print(f'非重复部件: {origin_id}')
# print(f'去重后部件总数：{unique_ids}')
# print(f'去重前部件总数: {files_count}')
# print(f'重复率:{dedup}')
# # print(f'设备ID列中不同的名称数量: {unique_device_ids}')
import pandas as pd
import os
def count_dedup(folder):
    log_path = os.path.join(folder, "count_log.txt")
    origin_dedupcount = 0
    origin_id = 0
    files_count = 0
    unique_ids = 0
    total_count = 0
    dedupcount = 0
    text = 0
    exclude_keywords = ['电缆终端头', '并沟线夹', 'C型线夹', '安普线夹']
    # 只需要一层 os.walk，它会自动递归所有目录
    for root, dirs, files in os.walk(folder):
        # 判断当前遍历到的文件夹名是不是目标文件夹
        if os.path.basename(root) == "设备编号汇总最终结果":
            
            for file in files:
                # 增加一个容错：只处理 Excel 文件，防止读到隐藏文件报错
                if not (file.endswith('.xlsx') or file.endswith('.xls')):
                    continue
                # 排除打开 Excel 时产生的 ~$ 开头的临时隐藏文件
                if file.startswith('~$'):
                    continue
                    
                excel_path = os.path.join(root, file)
                try:
                    df = pd.read_excel(excel_path)
                except Exception as e:
                    print(f"读取文件出错跳过: {excel_path}, 错误: {e}")
                    continue

                devicename_col = '设备ID'
                filename_col = '文件名'
                device_id_col = '设备去重后ID(匹配点数最多)'
                
                # 你的核心处理逻辑保持不变
                mask = ~df[devicename_col].astype(str).str.contains('|'.join(exclude_keywords))
                filename_count = df.loc[mask, devicename_col].dropna().shape[0]
                
                if df.loc[mask, filename_col].shape[0] > 0:  
                    max_filename_dup_count = df.loc[mask, filename_col].value_counts().max()
                else:
                    max_filename_dup_count = 0  
                    
                unique_device_ids = df.loc[mask, device_id_col].dropna().nunique()

                origin_id += max_filename_dup_count 
                unique_ids += unique_device_ids 
                files_count += filename_count 

    # 防止分母为0导致报错
    if (files_count - origin_id) != 0:
        dedup = (unique_ids - origin_id) / (files_count - origin_id)
    else:
        dedup = 0
# 假设你的日志文件路径变量叫 log_path
# （如果在 run_all 里，就是你拼接好的 root_folder + "process_log.txt"）

    log_content = (
        f"非重复部件: {origin_id}\n"
        f"去重后部件总数：{unique_ids}\n"
        f"去重前部件总数: {files_count}\n"
        f"重复率:{dedup}\n"
        f"------------------------------\n"
    )

    # 打印到控制台（如果你既想看，又想存）
    print(log_content)

    # 写入到日志文件
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(log_content)
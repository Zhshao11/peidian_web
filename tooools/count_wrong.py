import pandas as pd
import re
import os

# 提取设备种类（去掉末尾数字）
def extract_category(device_id):
    if pd.isna(device_id):
        return None
    return re.sub(r'\d+$', '', str(device_id)).strip()

# 文件夹路径
folder_path = "/mnt/sda/zhushihao/learning/tooools/dedup_excel/设备编号汇总最终结果420_1117"  # 修改为你的文件夹路径

# 全局统计
all_diff_rows = []   # 保存所有不同种类的行
all_combo_counts = {}  # 保存错误组合统计（合并对称）

# 遍历文件夹里的 Excel 文件
for filename in os.listdir(folder_path):
    if filename.endswith(".xlsx") or filename.endswith(".xls"):
        file_path = os.path.join(folder_path, filename)
        print(f"\n===== 处理文件: {filename} =====")
        
        try:
            df = pd.read_excel(file_path)

            # 提取种类
            df["设备id_种类"] = df["设备ID"].apply(extract_category)
            df["去重后id_种类"] = df["设备去重后ID(匹配点数最多)"].apply(extract_category)

            # 找出不同种类的行
            diff_rows = df[df["设备id_种类"] != df["去重后id_种类"]]

            # 累加到全局统计
            all_diff_rows.append(diff_rows)

            # 当前文件统计数量
            count_diff = len(diff_rows)
            print("不同种类出现的次数：", count_diff)

            if count_diff > 0:
                # 统计不同错误组合出现的次数（合并对称组合）
                combo_counts = diff_rows.groupby(["设备id_种类", "去重后id_种类"]).size().reset_index(name="次数")
                for _, row in combo_counts.iterrows():
                    # 生成组合 key，保证对称性（按字典序排序）
                    key = tuple(sorted([row["设备id_种类"], row["去重后id_种类"]]))
                    all_combo_counts[key] = all_combo_counts.get(key, 0) + row["次数"]

        except Exception as e:
            print(f"读取文件出错: {e}")

# ==========================
# 所有 Excel 处理完成后输出总统计
# ==========================
print("\n===== 全部 Excel 汇总统计 =====")

if all_diff_rows:
    all_diff_rows = pd.concat(all_diff_rows, ignore_index=True)
    print("总的不同种类出现次数：", len(all_diff_rows))

    # 转换为 DataFrame
    combo_data = [{"设备种类A": k[0], "设备种类B": k[1], "次数": v} for k, v in all_combo_counts.items()]
    combo_df = pd.DataFrame(combo_data).sort_values(by="次数", ascending=False)

    # 保存到 Excel
    output_file = os.path.join(folder_path, "错误统计汇总.xlsx")
    with pd.ExcelWriter(output_file) as writer:
        all_diff_rows.to_excel(writer, sheet_name="错误明细", index=False)
        combo_df.to_excel(writer, sheet_name="错误组合统计", index=False)

    print(f"汇总结果已保存到: {output_file}")
else:
    print("没有发现任何不同种类。")

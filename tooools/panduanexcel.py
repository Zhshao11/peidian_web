import re
from openpyxl import load_workbook
from openpyxl.styles import PatternFill

# 提取英文部分（忽略大小写）
def extract_english(text):
    if not isinstance(text, str):
        return ""
    return ''.join(re.findall(r'[A-Za-z]+', text)).lower()

# 加载 Excel 文件
wb = load_workbook('/mnt/sda/zhushihao/learning/tooools/excel/设备编号汇总最终结果test_pair copy 5k.xlsx')
ws = wb.active  # 或 wb['SheetName']

# 默认填充（清除背景色）
default_fill = PatternFill(fill_type=None)

# 遍历行
for row in ws.iter_rows(min_row=2):  # 跳过表头
    b_cell = row[1]  # B列
    c_cell = row[2]  # C列

    b_english = extract_english(b_cell.value)
    c_english = extract_english(c_cell.value)

    if b_english != c_english:
        # 取消高亮
        b_cell.fill = default_fill
        # 替换 C 列的值为 B 列的值
        c_cell.value = b_cell.value
        print(f"第 {b_cell.row} 行：英文不同，已替换 C列内容并取消高亮")
    else:
        print(f"第 {b_cell.row} 行：英文相同")

# 保存结果
wb.save('/mnt/sda/zhushihao/learning/tooools/excel/设备编号汇总_高亮test_pair copy 67updated_file.xlsx')
print("处理完成，保存为 updated_file.xlsx")

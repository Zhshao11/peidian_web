import matplotlib.pyplot as plt
from collections import defaultdict
from matplotlib import font_manager

# 设置中文字体
font_path = "/mnt/sda/zhushihao/learning/tooools/simhei.ttf"
font_prop = font_manager.FontProperties(fname=font_path)

# 标签和计数数据（第一组数据）
data1 = [
    ("绝缘子", 50033),
    ("刀闸", 14426),
    ("断路器", 2148),
    ("跌落式熔断器", 10199),
    ("避雷器", 17544),
    ("变压器套管", 30871)
]

# 标签和计数数据（第二组数据）
data2 = [
    ("绝缘子", 0),
    ("刀闸", 0),
    ("断路器", 0),
    ("跌落式熔断器", 0),
    ("避雷器", 0),
    ("变压器套管", 0)
]

# 使用 defaultdict 合并计数数据
count_dict = defaultdict(int)

# 合并两组数据
for label, count in data1 + data2:
    count_dict[label] += count

# 对数据按计数降序排序
sorted_items = sorted(count_dict.items(), key=lambda x: x[1], reverse=True)
sorted_labels = [item[0] for item in sorted_items]
sorted_counts = [item[1] for item in sorted_items]

# 绘制柱状图
plt.figure(figsize=(8, 6))
bars = plt.bar(sorted_labels, sorted_counts, color='skyblue')

# 设置标题和坐标轴标签（加中文字体）
plt.xlabel("类别", fontsize=12, fontproperties=font_prop)
plt.ylabel("数量", fontsize=12, fontproperties=font_prop)
# plt.title("标签计数合并柱状图（按数量排序）", fontsize=16, fontproperties=font_prop)

# 设置 x 轴刻度标签（使用中文字体）
plt.xticks(rotation=45, ha="right", fontproperties=font_prop)

# 添加网格
plt.grid(True, axis='y', linestyle='--', alpha=0.7)

# 在柱状图上方显示数值
for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width() / 2, yval + 500,
             str(yval), ha='center', va='bottom', fontsize=10, fontproperties=font_prop)

# 自动调整布局避免标签遮挡
plt.tight_layout()

# 保存图像
filename = "/mnt/sda/zhushihao/learning/tooools/count_with_values.png"
plt.savefig(filename, format='png', dpi=300)
plt.show()
plt.close()

print(f"已保存图像: {filename}")

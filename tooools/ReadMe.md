# tooools
- extract1000.py
    从文件夹中提取1000张图片以及对应的json文件
- homo.py
    对图像和json文件实施轻微的仿射变换，生成新图和对应的json文件
- batch_homo.py
    对文件夹里的1000张图片和对应的json文件实现homo的仿射变换
- visual.py
    将标注的json文件在图像上可视化
- count_labels.py
    对文件夹里面的json文件里的标签进行统计
- extractGPS.py
    提取图片里的经纬度（必须是原图）
- set_number.py
    给json里的设备编号
- run_all.py
    跑未优化时间的匹配去重代码
- run_youhua_all.py
    跑优化时间的匹配去重代码（向量检索库）
- panduanexcel.py
    去重后会有跨类误去重的问题，这个用来判断并将误去重的部件编号进行恢复
- oneline.py
    进行去重可视化（只在单部件之间进行连线）
- tooools/count_files.py
    判断文件里包含多少图片（文件-子文件夹-图片类型）
- 去重流程（从提取数据集开始）
.......--->batch_homo生成场景数据集--->tooools/count_files.py统计一下总共多少图像--->每个源图像对应一个场景文件夹（生成数据集）
对于每个文件夹--->执行set_number.py（对设备进行编号）--->执行device_dedup.py（对场景文件夹进行取重）

# jiaxin的去重步骤
1.先run_alll_313.py设置设备Id
2.然后去把标签格式变一下（jiaxin_label2labelme.py）
3.然后进行去重(run_alll_313.py)
4.添加过热excel
5.oneline_new可视化
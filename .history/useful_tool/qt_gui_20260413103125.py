import os
import sys
import subprocess
import threading
from datetime import datetime
import sys
sys.path.append('/mnt/sda/zhushihao/learning')
sys.path.insert(0, os.path.dirname(__file__))
# PyQt5 imports
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QFileDialog,
    QComboBox, QGroupBox, QProgressBar, QMessageBox, QCheckBox,
    QScrollArea, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt5.QtGui import QFont, QIcon, QTextCursor

# ============================================================
# Pipeline Worker Thread
# ============================================================
class PipelineWorker(QThread):
    progress = pyqtSignal(str)
    finished = pyqtSignal(bool, str)
    step_changed = pyqtSignal(int, str)  # step index, step name

    STEP_NAMES = [
        "编号 (Set Number)",
        "标签格式转换 (Format Convert)",
        "去重匹配 (Deduplication)",
        "去重统计 (Count Results)",
        "添加过热标签 (Add Overheating)",
        "生成可视化 (Visualization)",
    ]

    def __init__(self, root_folder, use_loftr, parent=None):
        super().__init__(parent)
        self.root_folder = root_folder
        self.use_loftr = use_loftr
        self._running = True

    def run(self):
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            self._run_pipeline(script_dir)
        except Exception as e:
            self.finished.emit(False, str(e))

    def _run_pipeline(self, script_dir):
        import time
        from MINIMA.matcher import RomaMatcher

        # Determine matcher flag: True = LoFTR, False = MINIMA
        flag = self.use_loftr

        matcher = RomaMatcher()
        t0 = time.time()

        # Step 1: Set Number
        self.step_changed.emit(0, self.STEP_NAMES[0])
        self.progress.emit("=== 步骤 1/6: 开始编号 ===")
        fg = 0
        for item in os.listdir(self.root_folder):
            full_path = os.path.join(self.root_folder, item)
            if os.path.isdir(full_path):
                self._set_number(full_path, flag)
                fg += 1
        self.progress.emit("编号完成！\n")

        # Step 2: Convert label format
        self.step_changed.emit(1, self.STEP_NAMES[1])
        self.progress.emit("=== 步骤 2/6: 标签格式转换 ===")
        for item in os.listdir(self.root_folder):
            full_path = os.path.join(self.root_folder, item)
            if os.path.isdir(full_path):
                self._batch_process_json(full_path, full_path)
        self.progress.emit("标签格式转换完成！\n")

        # Step 3: Dedup
        self.step_changed.emit(2, self.STEP_NAMES[2])
        self.progress.emit("=== 步骤 3/6: 开始去重匹配 ===")
        for item in os.listdir(self.root_folder):
            full_path = os.path.join(self.root_folder, item)
            if os.path.isdir(full_path):
                self._dedup(full_path, matcher, flag)
                log_path = os.path.join(self.root_folder, "process_log.txt")
                with open(log_path, "a", encoding="utf-8") as f:
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    f.write(f"[{timestamp}] 已完成处理目录: {full_path}\n")
        self.progress.emit("所有子文件夹处理完毕！\n")

        # Step 4: Count dedup
        self.step_changed.emit(3, self.STEP_NAMES[3])
        self.progress.emit("=== 步骤 4/6: 去重统计 ===")
        self._count_dedup(self.root_folder)
        self.progress.emit("去重统计完成！\n")

        # Step 5: Add overheating labels
        self.step_changed.emit(4, self.STEP_NAMES[4])
        self.progress.emit("=== 步骤 5/6: 添加过热标签 ===")
        TARGET_FOLDER_NAME = "设备编号汇总最终结果_添加过热"
        for root, dirs, files in os.walk(self.root_folder):
            dirs[:] = [d for d in dirs if d != TARGET_FOLDER_NAME and not d.startswith("设备")]
            for dir_name in dirs:
                input_dir = os.path.join(root, dir_name)
                output_path = os.path.join(input_dir, TARGET_FOLDER_NAME)
                config = {
                    "excel_root": os.path.join(input_dir, "设备编号汇总最终结果"),
                    "json_root": input_dir,
                    "output_root": output_path
                }
                self._add_overheating_label(**config)
        self.progress.emit("过热结果添加完成！\n")

        # Step 6: Visualization
        self.step_changed.emit(5, self.STEP_NAMES[5])
        self.progress.emit("=== 步骤 6/6: 生成可视化 ===")
        for root, dirs, files in os.walk(self.root_folder):
            for dir_name in dirs:
                root_subfolder = os.path.join(root, dir_name)
                dirs_list = [d for d in os.listdir(root_subfolder)
                             if os.path.isdir(os.path.join(root_subfolder, d))]
                for d in dirs_list:
                    self._visualize(root_subfolder, d)
        self.progress.emit("可视化完成！\n")
        self.progress.emit(f"总运行时间：{time.time() - t0:.2f} 秒")

        self.finished.emit(True, f"处理完成！总耗时 {time.time() - t0:.2f} 秒")

    # ---- wrapped subprocess/module calls ----
    def _set_number(self, folder_path, flag):
        from assign_device_number import save_deviceid_jiaxin
        import json
        from collections import Counter
        from tqdm import tqdm

        label_counter = Counter()

        for subdir, _, files in os.walk(folder_path):
            for file in files:
                if file.endswith('.json'):
                    json_path = os.path.join(subdir, file)
                    try:
                        with open(json_path, 'r+', encoding='utf-8') as f:
                            data = json.load(f)
                            shapes = data.get('results', [])
                            for i, shape in enumerate(shapes):
                                label = shape.get('label')
                                points = shape.get('boundary_point', [])
                                if points:
                                    label_counter[label] += 1
                                    data['results'][i]['number'] = f"{label}{label_counter[label]}"
                            f.seek(0)
                            json.dump(data, f, ensure_ascii=False, indent=4)
                            f.truncate()
                    except Exception as e:
                        self.progress.emit(f"编号处理文件 {json_path} 出错: {e}")

        target_excel_root = folder_path + "设备编号初始化"
        target_excel_path = target_excel_root + os.path.basename(folder_path) + '.xlsx'
        os.makedirs(os.path.dirname(target_excel_path), exist_ok=True)
        save_deviceid_jiaxin(folder_path, target_excel_path)
        self.progress.emit(f"  -> {os.path.basename(folder_path)} 编号完成")

    def _batch_process_json(self, input_dir, output_dir):
        import json as json_mod
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        files = [f for f in os.listdir(input_dir) if f.endswith('.json')]
        if not files:
            return

        def rename_keys(data):
            if isinstance(data, dict):
                new_data = {}
                for key, value in data.items():
                    new_key = key
                    if key == "results":
                        new_key = "shapes"
                    elif key == "boundary_point":
                        new_key = "points"
                    new_data[new_key] = rename_keys(value)
                return new_data
            elif isinstance(data, list):
                return [rename_keys(item) for item in data]
            else:
                return data

        for filename in files:
            input_path = os.path.join(input_dir, filename)
            output_path = os.path.join(output_dir, filename)
            try:
                with open(input_path, 'r', encoding='utf-8') as f:
                    data = json_mod.load(f)
                processed_data = rename_keys(data)
                with open(output_path, 'w', encoding='utf-8') as f:
                    json_mod.dump(processed_data, f, ensure_ascii=False, indent=4)
            except Exception as e:
                self.progress.emit(f"  格式转换出错 {filename}: {e}")

    def _dedup(self, folder_path, matcher, flag):
        # Inline dedup logic (avoid re-import issues)
        import json as json_mod
        import numpy as np
        from LoFTR.demo.demo import read_polygon_from_json, match

        runtime_root_path = os.path.join(os.path.dirname(__file__), 'runtime')
        folder_name = os.path.basename(folder_path)

        def _save_new_deviceid(folder_path, huizong_path, quchong_path):
            # Inline minimal version - delegates to json_to_excel
            pass

        from json_to_excel import save_new_deviceid, highlight, extract_source

        huizong_excel_root = folder_path + "设备编号初始化/"
        huizong_excel_path = huizong_excel_root + folder_name + '.xlsx'
        os.makedirs(os.path.dirname(huizong_excel_path), exist_ok=True)
        quchonghou_excel_root = folder_path + "设备编号汇总去重后/"
        quchonghou_excel_path = quchonghou_excel_root + folder_name + ".xlsx"
        os.makedirs(os.path.dirname(quchonghou_excel_path), exist_ok=True)
        source_excel_root = folder_path + "设备编号汇总_添加来源图片/"
        source_excel_path = source_excel_root + folder_name + ".xlsx"
        os.makedirs(os.path.dirname(source_excel_path), exist_ok=True)
        highlight_excel_root = folder_path + "设备编号汇总最终结果/"
        highlight_excel_path = highlight_excel_root + folder_name + ".xlsx"
        os.makedirs(os.path.dirname(highlight_excel_path), exist_ok=True)

        def check_commonlabel(label0_pth, label1_pth):
            label0, label1 = [], []
            with open(label0_pth, 'r', encoding='utf-8') as f:
                data = json_mod.load(f)
                for shape in data.get('shapes', []):
                    label0.append(shape.get('label'))
            with open(label1_pth, 'r', encoding='utf-8') as f:
                data = json_mod.load(f)
                for shape in data.get('shapes', []):
                    label1.append(shape.get('label'))
            return set(label0) & set(label1)

        def extract_match_indices(label_pth, mkpts):
            region = read_polygon_from_json(label_pth)
            total_indices = []
            for i in range(len(region)):
                try:
                    inside_flags = region[i].contains_points(mkpts)
                    mkpts_inside = mkpts[inside_flags]
                    inside_indices = [np.where((mkpts == pt).all(axis=1))[0][0]
                                      for pt in mkpts_inside]
                    total_indices.extend(inside_indices)
                except:
                    pass
            return region, total_indices

        self.progress.emit(f"  -> 开始处理 {folder_name}")

        for subdir, _, files in os.walk(folder_path):
            json_paths, image_paths = [], []
            files_dir = subdir
            for file in files:
                if file.lower().endswith(('.jpg', '.png', '.jpeg')):
                    base_name = os.path.splitext(file)[0]
                    if base_name.endswith('_vis'):
                        continue
                    json_filename = base_name + '_overheating' + '.json'
                    json_path = os.path.join(files_dir, json_filename)
                    file_path = os.path.join(files_dir, file)
                    image_paths.append(file_path)
                    json_paths.append(json_path)

            if len(image_paths) > 1:
                for k in range(len(image_paths) - 1):
                    for j in range(k + 1, len(image_paths)):
                        img0_pth = image_paths[k]
                        img1_pth = image_paths[j]
                        label0_pth = json_paths[k]
                        label1_pth = json_paths[j]
                        common_labels = check_commonlabel(label0_pth, label1_pth)
                        if common_labels:
                            try:
                                if flag:
                                    mkpts0, mkpts1, mconf = match(img0_pth, img1_pth)
                                else:
                                    mkpts0, mkpts1, mconf = matcher.match(img0_pth, img1_pth)

                                region0, total_indices0 = extract_match_indices(label0_pth, mkpts0)
                                region1, total_indices1 = extract_match_indices(label1_pth, mkpts1)
                                total_indices = list(set(total_indices0) & set(total_indices1))
                                if not total_indices:
                                    continue

                                mkpts1_inside = mkpts1[total_indices]
                                mkpts0_inside = mkpts0[total_indices]

                                with open(label0_pth, 'r', encoding='utf-8') as f:
                                    data0 = json_mod.load(f)
                                with open(label1_pth, 'r', encoding='utf-8') as f:
                                    data1 = json_mod.load(f)

                                for index, region in region1.items():
                                    contains1 = region.contains_points(mkpts1_inside)
                                    indices_inside = np.where(contains1)[0]
                                    points_inside = mkpts0_inside[indices_inside]
                                    try:
                                        if 'change_points' not in data1['shapes'][index]:
                                            data1['shapes'][index]['change_points'] = 0
                                        for index1, region00 in region0.items():
                                            contains0 = region00.contains_points(points_inside)
                                            if np.sum(contains0) > data1["shapes"][index]["change_points"]:
                                                if "new_number" in data0["shapes"][index1]:
                                                    data1["shapes"][index]["new_number"] = data0["shapes"][index1]["new_number"]
                                                    data1["shapes"][index]["change_points"] = int(np.sum(contains0))
                                    except:
                                        pass

                                with open(label0_pth, 'w', encoding='utf-8') as f:
                                    json_mod.dump(data0, f, ensure_ascii=False, indent=4)
                                with open(label1_pth, 'w', encoding='utf-8') as f:
                                    json_mod.dump(data1, f, ensure_ascii=False, indent=4)
                            except Exception as e:
                                pass  # skip failed pairs silently

        save_new_deviceid(folder_path, huizong_excel_path, quchonghou_excel_path)
        extract_source(quchonghou_excel_path, source_excel_path)
        highlight(source_excel_path, highlight_excel_path)

    def _count_dedup(self, folder):
        import pandas as pd
        log_path = os.path.join(folder, "count_log.txt")
        origin_id = 0
        unique_ids = 0
        files_count = 0
        exclude_keywords = ['电缆终端头', '并沟线夹', 'C型线夹', '安普线夹']

        for root, dirs, files in os.walk(folder):
            if os.path.basename(root) == "设备编号汇总最终结果":
                for file in files:
                    if not (file.endswith('.xlsx') or file.endswith('.xls')):
                        continue
                    if file.startswith('~$'):
                        continue
                    excel_path = os.path.join(root, file)
                    try:
                        df = pd.read_excel(excel_path)
                    except:
                        continue

                    devicename_col = '设备ID'
                    filename_col = '文件名'
                    device_id_col = '设备去重后ID(匹配点数最多)'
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

        if (files_count - origin_id) != 0:
            dedup_rate = (unique_ids - origin_id) / (files_count - origin_id)
        else:
            dedup_rate = 0

        log_content = (
            f"非重复部件: {origin_id}\n"
            f"去重后部件总数：{unique_ids}\n"
            f"去重前部件总数: {files_count}\n"
            f"重复率:{dedup_rate}\n"
        )
        self.progress.emit(log_content)
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(log_content)

    def _add_overheating_label(self, excel_root, json_root, output_root):
        import pandas as pd
        import json as json_mod

        if not os.path.exists(output_root):
            os.makedirs(output_root)
        if not os.path.exists(excel_root):
            return

        excel_files = [f for f in os.listdir(excel_root)
                       if f.endswith('.xlsx') and not f.startswith('~$')]

        for excel_name in excel_files:
            excel_path = os.path.join(excel_root, excel_name)
            folder_name = os.path.splitext(excel_name)[0]
            current_json_dir = os.path.join(json_root, folder_name)
            if not os.path.exists(current_json_dir):
                continue

            df = pd.read_excel(excel_path)
            FILE_COL = '文件名'
            DEVICE_COL = '设备ID'
            RESULT_COL = '过热结果'
            json_cache = {}

            def get_overheating_val(row):
                file_name = str(row[FILE_COL])
                device_id = str(row[DEVICE_COL])
                if not file_name.lower().endswith('.json'):
                    file_name += '.json'
                if file_name not in json_cache:
                    json_path = os.path.join(current_json_dir, file_name)
                    if os.path.exists(json_path):
                        try:
                            with open(json_path, 'r', encoding='utf-8') as f:
                                data = json_mod.load(f)
                                json_cache[file_name] = {
                                    str(s.get('number')): s.get('overheating_result', '无字段')
                                    for s in data.get('shapes', [])
                                }
                        except:
                            json_cache[file_name] = {}
                    else:
                        json_cache[file_name] = {}
                return json_cache[file_name].get(device_id, "未找到设备")

            df[RESULT_COL] = df.apply(get_overheating_val, axis=1)
            save_path = os.path.join(output_root, f"Result_{excel_name}")
            df.to_excel(save_path, index=False)

    def _visualize(self, root_folder, subdir_name):
        from visualize_matching import process_folder
        process_folder(root_folder, subdir_name)


# ============================================================
# Main Window
# ============================================================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("配电图像去重工具 - 单场景管道")
        self.setMinimumSize(900, 700)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # ---- central widget & main layout ----
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(12)

        # ---- Title ----
        title_label = QLabel("配电图像去重工具 - 单场景管道")
        title_font = QFont("Microsoft YaHei", 16, QFont.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # ================================================
        # Section 1: Input Folder Selection
        # ================================================
        input_group = QGroupBox("1. 输入文件夹选择")
        input_layout = QVBoxLayout(input_group)
        input_layout.setSpacing(10)

        # Sub-label explanation
        hint_label = QLabel("请选择包含多个子文件夹的根目录，每个子文件夹应包含图片和对应的 JSON 标注文件")
        hint_label.setStyleSheet("color: #666; font-size: 12px;")
        hint_label.setWordWrap(True)
        input_layout.addWidget(hint_label)

        folder_row = QHBoxLayout()
        self.folder_input = QLineEdit()
        self.folder_input.setPlaceholderText("点击「浏览」选择输入根目录...")
        self.folder_input.setReadOnly(True)
        folder_row.addWidget(self.folder_input)

        browse_btn = QPushButton("浏览...")
        browse_btn.clicked.connect(self.browse_folder)
        folder_row.addWidget(browse_btn)
        input_layout.addLayout(folder_row)

        # Show selected path
        self.folder_label = QLabel("未选择文件夹")
        self.folder_label.setStyleSheet("color: #888; font-size: 11px;")
        self.folder_label.setWordWrap(True)
        input_layout.addWidget(self.folder_label)

        main_layout.addWidget(input_group)

        # ================================================
        # Section 2: Matching Options
        # ================================================
        options_group = QGroupBox("2. 匹配选项")
        options_layout = QVBoxLayout(options_group)

        # Matcher selection
        matcher_row = QHBoxLayout()
        matcher_row.addWidget(QLabel("匹配算法:"))
        self.matcher_combo = QComboBox()
        self.matcher_combo.addItems(["MINIMA Matcher (快速)", "LoFTR Matcher (高精度)"])
        matcher_row.addWidget(self.matcher_combo)
        matcher_row.addStretch()
        options_layout.addLayout(matcher_row)

        # Matcher description
        self.matcher_desc = QLabel(
            "MINIMA: 基于 MINIMA 模型的快速特征匹配，适合大规模图像处理\n"
            "LoFTR: 基于 LoFTR 的Transformer特征匹配，精度更高但速度较慢"
        )
        self.matcher_desc.setStyleSheet("color: #555; font-size: 11px; background: #f5f5f5; padding: 6px;")
        self.matcher_desc.setWordWrap(True)
        options_layout.addWidget(self.matcher_desc)

        main_layout.addWidget(options_group)

        # ================================================
        # Section 3: Progress Display
        # ================================================
        progress_group = QGroupBox("3. 处理进度")
        progress_layout = QVBoxLayout(progress_group)

        # Step indicator
        self.step_label = QLabel("等待开始...")
        self.step_label.setStyleSheet("font-weight: bold; color: #333;")
        progress_layout.addWidget(self.step_label)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 6)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%p% (步骤 %v/6)")
        progress_layout.addWidget(self.progress_bar)

        # Step list
        step_names = [
            "1. 编号",
            "2. 标签转换",
            "3. 去重匹配",
            "4. 去重统计",
            "5. 过热标签",
            "6. 可视化",
        ]
        self.step_indicators = []
        step_grid = QHBoxLayout()
        for name in step_names:
            lbl = QLabel(name)
            lbl.setStyleSheet("color: #aaa; font-size: 11px; padding: 2px;")
            lbl.setAlignment(Qt.AlignCenter)
            self.step_indicators.append(lbl)
            step_grid.addWidget(lbl)
        progress_layout.addLayout(step_grid)

        main_layout.addWidget(progress_group)

        # ================================================
        # Section 4: Log Output
        # ================================================
        log_group = QGroupBox("4. 运行日志")
        log_layout = QVBoxLayout(log_group)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setStyleSheet(
            "QTextEdit { background: #1e1e1e; color: #d4d4d4; "
            "font-family: 'Courier New', monospace; font-size: 12px; }"
        )
        self.log_text.setMaximumHeight(200)
        log_layout.addWidget(self.log_text)

        main_layout.addWidget(log_group)

        # ================================================
        # Section 5: Action Buttons
        # ================================================
        btn_layout = QHBoxLayout()

        self.start_btn = QPushButton("开始处理")
        self.start_btn.setStyleSheet(
            "QPushButton { background: #0078d4; color: white; font-size: 14px; "
            "font-weight: bold; padding: 10px; border-radius: 4px; }"
            "QPushButton:disabled { background: #aaa; }"
        )
        self.start_btn.clicked.connect(self.start_pipeline)
        btn_layout.addWidget(self.start_btn)

        self.open_result_btn = QPushButton("打开结果目录")
        self.open_result_btn.setEnabled(False)
        self.open_result_btn.clicked.connect(self.open_result_folder)
        btn_layout.addWidget(self.open_result_btn)

        self.open_vis_btn = QPushButton("打开可视化结果")
        self.open_vis_btn.setEnabled(False)
        self.open_vis_btn.clicked.connect(self.open_vis_folder)
        btn_layout.addWidget(self.open_vis_btn)

        self.clear_btn = QPushButton("清空日志")
        self.clear_btn.clicked.connect(lambda: self.log_text.clear())
        btn_layout.addWidget(self.clear_btn)

        main_layout.addLayout(btn_layout)

        # ================================================
        # Status Bar
        # ================================================
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("color: #666; font-size: 12px;")
        main_layout.addWidget(self.status_label)

    # ---- Slot methods ----
    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self, "选择输入根目录", "/mnt/sda/zhushihao/learning/peidian"
        )
        if folder:
            self.folder_input.setText(folder)
            self.folder_label.setText(f"已选择: {folder}")
            self.start_btn.setEnabled(True)

    def log(self, msg):
        self.log_text.append(msg)
        self.log_text.moveCursor(QTextCursor.End)

    def update_step_indicator(self, step_index, step_name):
        for i, lbl in enumerate(self.step_indicators):
            if i == step_index:
                lbl.setStyleSheet("color: #0078d4; font-size: 11px; font-weight: bold; padding: 2px;")
            else:
                lbl.setStyleSheet("color: #aaa; font-size: 11px; padding: 2px;")
        self.progress_bar.setValue(step_index + 1)
        self.step_label.setText(f"当前步骤: {step_name}")

    def start_pipeline(self):
        root_folder = self.folder_input.text().strip()
        if not root_folder:
            QMessageBox.warning(self, "警告", "请先选择输入文件夹！")
            return

        if not os.path.isdir(root_folder):
            QMessageBox.warning(self, "警告", "选择的文件夹不存在！")
            return

        # Check subfolders exist
        subfolders = [d for d in os.listdir(root_folder)
                      if os.path.isdir(os.path.join(root_folder, d))]
        if not subfolders:
            QMessageBox.warning(self, "警告", "选择的文件夹内没有子文件夹！")
            return

        self.log("=" * 50)
        self.log(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始处理...")
        self.log(f"输入目录: {root_folder}")
        self.log(f"子文件夹数: {len(subfolders)}")

        use_loftr = (self.matcher_combo.currentIndex() == 1)
        self.log(f"匹配算法: {'LoFTR' if use_loftr else 'MINIMA'}")
        self.log("=" * 50)

        self.start_btn.setEnabled(False)
        self.open_result_btn.setEnabled(False)
        self.open_vis_btn.setEnabled(False)
        self.status_label.setText("处理中...")

        # Reset step indicators
        self.progress_bar.setValue(0)
        for i, lbl in enumerate(self.step_indicators):
            lbl.setStyleSheet("color: #aaa; font-size: 11px; padding: 2px;")
        self.step_label.setText("等待开始...")

        self.worker = PipelineWorker(root_folder, use_loftr)
        self.worker.progress.connect(self.log)
        self.worker.step_changed.connect(self.update_step_indicator)
        self.worker.finished.connect(self.on_pipeline_finished)
        self.worker.start()

    def on_pipeline_finished(self, success, message):
        self.start_btn.setEnabled(True)
        self.status_label.setText(message if success else f"失败: {message}")
        self.progress_bar.setValue(6 if success else self.progress_bar.value())

        if success:
            self.open_result_btn.setEnabled(True)
            self.open_vis_btn.setEnabled(True)
            self.log("=" * 50)
            self.log("[完成] 所有步骤处理完毕！")
            self.log("[提示] 点击「打开结果目录」查看 Excel 统计结果")
            self.log("[提示] 点击「打开可视化结果」查看匹配可视化图像")
            self.log("=" * 50)
            QMessageBox.information(self, "完成", message)
        else:
            self.log(f"[错误] {message}")
            QMessageBox.critical(self, "错误", message)

    def open_result_folder(self):
        root = self.folder_input.text().strip()
        if root:
            result_path = os.path.join(root, "vis")
            if os.path.exists(result_path):
                subprocess.run(["xdg-open", result_path])
            else:
                subprocess.run(["xdg-open", root])

    def open_vis_folder(self):
        root = self.folder_input.text().strip()
        if root:
            vis_path = os.path.join(root, "vis")
            if os.path.exists(vis_path):
                subprocess.run(["xdg-open", vis_path])
            else:
                subprocess.run(["xdg-open", root])


# ============================================================
# Entry Point
# ============================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Set application font
    from PyQt5.QtGui import QFont
    font = QFont("Microsoft YaHei", 10)
    app.setFont(font)

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

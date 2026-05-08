import os
import sys
import subprocess
import threading
from datetime import datetime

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
    """后台线程执行管道任务"""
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

    STEP_MAP = {
        "编号": 0,
        "标签格式转换": 1,
        "去重匹配": 2,
        "去重统计": 3,
        "添加过热标签": 4,
        "生成可视化": 5,
        "完成": 5,
        "错误": -1,
    }

    def __init__(self, root_folder, use_loftr, parent=None):
        super().__init__(parent)
        self.root_folder = root_folder
        self.use_loftr = use_loftr
        self._running = True

    def run(self):
        try:
            # 导入管道模块
            from pipeline_single_copy import run_pipeline

            def progress_callback(step_name, message):
                step_index = self.STEP_MAP.get(step_name, -1)
                if step_index >= 0:
                    self.step_changed.emit(step_index, self.STEP_NAMES[step_index])
                self.progress.emit(message)

            success, message, elapsed = run_pipeline(
                self.root_folder,
                use_loftr=self.use_loftr,
                progress_callback=progress_callback
            )

            if success:
                self.finished.emit(True, message)
            else:
                self.finished.emit(False, message)

        except Exception as e:
            import traceback
            error_msg = f"运行出错: {str(e)}\n{traceback.format_exc()}"
            self.progress.emit(error_msg)
            self.finished.emit(False, error_msg)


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
        hint_label = QLabel("请选择根目录（包含多个 sub 子文件夹，每个 sub 含图片和 JSON）")
        hint_label.setStyleSheet("color: #666; font-size: 12px;")
        hint_label.setWordWrap(True)
        input_layout.addWidget(hint_label)

        folder_row = QHBoxLayout()
        self.folder_input = QLineEdit()
        self.folder_input.setPlaceholderText("点击「浏览」选择根目录...")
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

        # Sub-folder display
        self.subfolder_label = QLabel("")
        self.subfolder_label.setStyleSheet("color: #555; font-size: 11px;")
        self.subfolder_label.setWordWrap(True)
        input_layout.addWidget(self.subfolder_label)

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
            self, "选择根目录（包含 sub 子文件夹）", "/mnt/sda/zhushihao/learning/peidian"
        )
        if folder:
            self.folder_input.setText(folder)
            self.folder_label.setText(f"已选择: {folder}")

            # 列出 sub 文件夹
            subfolders = [d for d in os.listdir(folder)
                          if os.path.isdir(os.path.join(folder, d)) and not d.startswith("设备")]
            if subfolders:
                self.subfolder_label.setText(f"子文件夹 ({len(subfolders)}): {', '.join(subfolders[:5])}{'...' if len(subfolders) > 5 else ''}")
            else:
                self.subfolder_label.setText("未找到子文件夹")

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
            self.log(f"[结果] Excel: {{根文件夹}}/设备编号汇总最终结果_添加过热/")
            self.log(f"[结果] 可视化: {{根文件夹}}/vis/")
            self.log("=" * 50)
            QMessageBox.information(self, "完成", message)
        else:
            self.log(f"[错误] {message}")
            QMessageBox.critical(self, "错误", message)

    def open_result_folder(self):
        """打开 Excel 结果目录: 根文件夹/设备编号汇总最终结果_添加过热/"""
        root = self.folder_input.text().strip()
        if root:
            result_path = os.path.join(root, "设备编号汇总最终结果_添加过热")
            if os.path.exists(result_path):
                subprocess.run(["xdg-open", result_path])
            else:
                QMessageBox.information(self, "提示", f"结果目录不存在:\n{result_path}")

    def open_vis_folder(self):
        """打开可视化结果目录: 根文件夹/vis/"""
        root = self.folder_input.text().strip()
        if root:
            vis_path = os.path.join(root, "vis")
            if os.path.exists(vis_path):
                subprocess.run(["xdg-open", vis_path])
            else:
                QMessageBox.information(self, "提示", f"可视化目录不存在:\n{vis_path}")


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
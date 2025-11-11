import sys
import os
import json
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QListWidget, QTextEdit, QLineEdit, QPushButton, QLabel,
                             QSplitter, QMessageBox, QFileDialog)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QIcon, QPalette, QColor


class NoteTakingApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Python 笔记软件")
        self.setGeometry(100, 100, 1600, 1200)

        # 设置应用图标
        self.setWindowIcon(QIcon(self.create_icon()))

        # 初始化UI
        self.init_ui()

        # 笔记数据
        self.notes = []
        self.current_note_index = -1
        self.notes_file = "notes.json"

        # 获取用户文档目录
        documents_path = os.path.join(os.path.expanduser("~"), "Documents")
        self.notes_dir = os.path.join(documents_path, "PythonNotes")

        # 创建笔记目录（如果不存在）
        if not os.path.exists(self.notes_dir):
            os.makedirs(self.notes_dir)

        self.notes_file = os.path.join(self.notes_dir, "notes.json")

        # 加载笔记
        self.load_notes()

        # 设置样式
        self.set_style()

    def create_icon(self):
        # 创建一个简单的应用图标
        from PyQt5.QtGui import QPixmap, QPainter
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setBrush(QColor(70, 130, 180))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(8, 8, 48, 48)
        painter.setBrush(QColor(255, 255, 255))
        painter.drawEllipse(20, 20, 24, 24)
        painter.end()
        return pixmap

    def set_style(self):
        # 设置应用样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QListWidget {
                background-color: white;
                border: 1px solid #d0d0d0;
                border-radius: 5px;
                padding: 5px;
            }
            QTextEdit {
                background-color: white;
                border: 1px solid #d0d0d0;
                border-radius: 5px;
                padding: 10px;
                font-size: 28px;
            }
            QLineEdit {
                border: 1px solid #d0d0d0;
                border-radius: 5px;
                padding: 5px;
                font-size: 28px;
            }
            QPushButton {
                background-color: #4682b4;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 15px;
                font-size: 20px;
            }
            QPushButton:hover {
                background-color: #5a9bd4;
            }
            QPushButton:pressed {
                background-color: #3a6a8c;
            }
            QLabel {
                font-size: 20px;
            }
        """)

    def init_ui(self):
        # 创建主窗口部件
        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        # 主布局
        main_layout = QVBoxLayout(main_widget)

        # 创建分割器
        splitter = QSplitter(Qt.Horizontal)

        # 左侧面板 - 笔记列表
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        # 搜索框
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("搜索笔记...")
        self.search_box.textChanged.connect(self.search_notes)
        left_layout.addWidget(self.search_box)

        # 笔记列表
        self.notes_list = QListWidget()
        self.notes_list.itemSelectionChanged.connect(self.select_note)
        left_layout.addWidget(self.notes_list)

        # 按钮布局
        button_layout = QHBoxLayout()

        # 新建笔记按钮
        self.new_button = QPushButton("新建笔记")
        self.new_button.setIcon(QIcon.fromTheme("document-new"))
        self.new_button.clicked.connect(self.new_note)
        button_layout.addWidget(self.new_button)

        # 删除笔记按钮
        self.delete_button = QPushButton("删除笔记")
        self.delete_button.setIcon(QIcon.fromTheme("edit-delete"))
        self.delete_button.clicked.connect(self.delete_note)
        button_layout.addWidget(self.delete_button)

        left_layout.addLayout(button_layout)

        # 右侧面板 - 笔记编辑
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        # 笔记标题
        self.note_title = QLineEdit()
        self.note_title.setPlaceholderText("笔记标题")
        self.note_title.textChanged.connect(self.update_note_title)
        right_layout.addWidget(self.note_title)

        # 笔记内容
        self.note_content = QTextEdit()
        self.note_content.textChanged.connect(self.update_note_content)
        right_layout.addWidget(self.note_content)

        # 保存按钮
        self.save_button = QPushButton("保存笔记")
        self.save_button.setIcon(QIcon.fromTheme("document-save"))
        self.save_button.clicked.connect(self.save_notes)
        right_layout.addWidget(self.save_button)

        # 添加面板到分割器
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 600])

        main_layout.addWidget(splitter)

        # 状态栏
        self.statusBar().showMessage("就绪")

    def load_notes(self):
        # 从文件加载笔记
        if os.path.exists(self.notes_file):
            try:
                with open(self.notes_file, 'r', encoding='utf-8') as f:
                    self.notes = json.load(f)
            except:
                self.notes = []
        else:
            self.notes = []

        self.update_notes_list()

    def save_notes(self):
        # 保存笔记到文件
        try:
            with open(self.notes_file, 'w', encoding='utf-8') as f:
                json.dump(self.notes, f, ensure_ascii=False, indent=2)
            self.statusBar().showMessage("笔记已保存", 3000)
        except Exception as e:
            QMessageBox.critical(self, "保存错误", f"保存笔记时出错:\n{str(e)}")

    def update_notes_list(self):
        # 更新笔记列表
        self.notes_list.clear()
        for note in self.notes:
            self.notes_list.addItem(note['title'])

        # 如果有笔记，选择第一个
        if self.notes:
            self.notes_list.setCurrentRow(0)

    def new_note(self):
        # 创建新笔记
        new_note = {
            'title': "新笔记",
            'content': ""
        }
        self.notes.append(new_note)
        self.update_notes_list()
        self.notes_list.setCurrentRow(len(self.notes) - 1)
        self.statusBar().showMessage("已创建新笔记", 3000)

    def delete_note(self):
        # 删除当前笔记
        if self.current_note_index == -1:
            return

        reply = QMessageBox.question(self, '删除笔记',
                                     '确定要删除此笔记吗？',
                                     QMessageBox.Yes | QMessageBox.No,
                                     QMessageBox.No)

        if reply == QMessageBox.Yes:
            del self.notes[self.current_note_index]
            self.update_notes_list()
            self.current_note_index = -1
            self.note_title.clear()
            self.note_content.clear()
            self.statusBar().showMessage("笔记已删除", 3000)

    def select_note(self):
        # 选择笔记
        selected_items = self.notes_list.selectedItems()
        if not selected_items:
            return

        index = self.notes_list.row(selected_items[0])
        self.current_note_index = index

        # 显示笔记内容
        note = self.notes[index]
        self.note_title.setText(note['title'])
        self.note_content.setText(note['content'])

    def update_note_title(self):
        # 更新笔记标题
        if self.current_note_index == -1:
            return

        new_title = self.note_title.text()
        self.notes[self.current_note_index]['title'] = new_title

        # 更新列表中的标题
        self.notes_list.currentItem().setText(new_title)

    def update_note_content(self):
        # 更新笔记内容
        if self.current_note_index == -1:
            return

        self.notes[self.current_note_index]['content'] = self.note_content.toPlainText()

    def search_notes(self):
        # 搜索笔记
        search_text = self.search_box.text().lower()

        if not search_text:
            self.update_notes_list()
            return

        self.notes_list.clear()
        for note in self.notes:
            if search_text in note['title'].lower() or search_text in note['content'].lower():
                self.notes_list.addItem(note['title'])

    def closeEvent(self, event):
        # 关闭应用时保存笔记
        self.save_notes()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # 设置应用字体
    font = QFont()
    font.setFamily("Arial")
    font.setPointSize(10)
    app.setFont(font)

    window = NoteTakingApp()
    window.show()
    sys.exit(app.exec_())
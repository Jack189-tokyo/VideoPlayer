# test_pyqt5.py
import sys
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout
from PyQt5.QtCore import Qt


def test_pyqt5():
    """测试PyQt5是否正常安装"""
    app = QApplication(sys.argv)

    # 创建主窗口
    window = QWidget()
    window.setWindowTitle("PyQt5测试")
    window.setGeometry(100, 100, 400, 200)

    # 创建布局
    layout = QVBoxLayout()

    # 添加标签
    label = QLabel("✅ PyQt5安装成功！")
    label.setAlignment(Qt.AlignCenter)
    label.setStyleSheet("font-size: 20px; color: green; padding: 20px;")

    layout.addWidget(label)
    window.setLayout(layout)

    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    test_pyqt5()
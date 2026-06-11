import sys
import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QMenu, QMenuBar, QAction, 
                            QToolBar, QLabel, QStatusBar, QDialog, QMessageBox, QCalendarWidget,
                            QComboBox)
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl, QDateTime, QTimer, QDate, Qt
from PyQt5.QtGui import QIcon

class HelloDialog(QDialog):
    """弹出"你好"对话框"""
    def __init__(self, parent=None):
        super().__init__(parent)
        QMessageBox.information(self, "提示", "你好")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
        
    def initUI(self):
        # 设置窗口标题和大小
        self.setWindowTitle('AI资讯浏览器')
        self.resize(1024, 768)
        
        # 居中显示窗口
        self.centerWindow()
        
        # 创建菜单栏
        self.createMenus()
        
        # 创建工具栏
        self.createToolbars()
        
        # 创建工作区（内嵌浏览器）
        self.createWorkspace()
        
        # 创建状态栏
        self.createStatusBar()

    def on_date_selected(self):
        # 获取选中的日期
        selected_date = self.calendar.selectedDate()
        date_str = selected_date.toString("yyyy年MM月dd日 dddd")
        
        # 更新标签和状态栏
        self.info_label.setText(f"您选择的日期是: {date_str}")
        self.statusBar.showMessage(f"已选择: {date_str}")
        
    def centerWindow(self):
        """使窗口在屏幕中央显示"""
        frameGeometry = self.frameGeometry()
        centerPoint = QApplication.desktop().availableGeometry().center()
        frameGeometry.moveCenter(centerPoint)
        self.move(frameGeometry.topLeft())
        
    def createMenus(self):
        """创建菜单栏及菜单项"""
        # 创建资讯菜单
        infoMenu = self.menuBar().addMenu('资讯源')
        
        # 添加查询子菜单
        queryAction = QAction('公众号', self)
        queryAction.triggered.connect(self.showHelloDialog)
        infoMenu.addAction(queryAction)
        
        # 添加添加子菜单
        addAction = QAction('网站', self)
        addAction.triggered.connect(self.showHelloDialog)
        infoMenu.addAction(addAction)
        
        # 添加删除子菜单
        deleteAction = QAction('删除', self)
        deleteAction.triggered.connect(self.showHelloDialog)
        infoMenu.addAction(deleteAction)
        
        # 创建帮助菜单
        helpMenu = self.menuBar().addMenu('帮助')
        helpAction = QAction('帮助', self)
        helpAction.triggered.connect(self.showHelloDialog)
        helpMenu.addAction(helpAction)
        
    def createToolbars(self):
        """创建工具栏"""
        toolbar = QToolBar('工具栏', self)
        self.addToolBar(toolbar)
        # 设置工具栏样式
        toolbar.setStyleSheet("""
            QToolBar {
                background-color: #f0f0f0;
                spacing: 10px;
                padding: 5px;
            }
        """)
        
        # 添加咨询源按钮
        sourceAction = QAction('查看资讯源', self)
        sourceAction.triggered.connect(self.showHelloDialog)
        toolbar.addAction(sourceAction)
        
        # 添加日期选项
        dateLabel = QLabel(" 基准日期 ", self)
        toolbar.addWidget(dateLabel)
        
        dateCombo = QComboBox(self)
        # 添加最近7天的日期
        today = datetime.date.today()
        for i in range(7):
            date = today - datetime.timedelta(days=i)
            dateCombo.addItem(date.strftime("%Y-%m-%d"))
        toolbar.addWidget(dateCombo)

        # 添加日历组件到工具栏
        self.calendar = QCalendarWidget(self)
        # 设置日历样式
        self.calendar.setStyleSheet("""
            QCalendarWidget QWidget {
                alternate-background-color: #f5f5f5;
            }
            QCalendarWidget QHeaderView::section {
                background-color: #e0e0e0;
                padding: 5px;
                border: 1px solid #c0c0c0;
            }
            QCalendarWidget QAbstractItemView:enabled {
                selection-background-color: #4a90d9;
                selection-color: white;
            }
        """)
        
        # 设置日历属性
        self.calendar.setMinimumDate(QDate(2000, 1, 1))
        self.calendar.setMaximumDate(QDate(2100, 12, 31))
        self.calendar.setGridVisible(True)
        
        # 连接日期选择信号
        self.calendar.selectionChanged.connect(self.on_date_selected)
        
        # 将日历添加到工具栏
        toolbar.addWidget(self.calendar)



        # 添加咨询源按钮
        sourceAction = QAction('获取当天资讯', self)
        sourceAction.triggered.connect(self.showHelloDialog)
        toolbar.addAction(sourceAction)

        # 添加咨询源按钮
        sourceAction = QAction('获取最近七天资讯', self)
        sourceAction.triggered.connect(self.showHelloDialog)
        toolbar.addAction(sourceAction)
        
    def createWorkspace(self):
        """创建工作区，内嵌浏览器显示网易首页"""
        self.browser = QWebEngineView()
        self.browser.setUrl(QUrl("https://www.163.com"))
        self.setCentralWidget(self.browser)
        
    def createStatusBar(self):
        """创建状态栏，显示当前日期和时间"""
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        
        # 创建显示日期时间的标签
        self.timeLabel = QLabel()
        self.statusBar.addPermanentWidget(self.timeLabel)
        
        # 更新时间
        self.updateTime()
        
        # 设置定时器，每秒更新一次时间
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.updateTime)
        self.timer.start(1000)
        
    def updateTime(self):
        """更新状态栏中的时间显示"""
        current_time = QDateTime.currentDateTime()
        time_str = current_time.toString("yyyy-MM-dd HH:mm:ss")
        self.timeLabel.setText(time_str)
        
    def showHelloDialog(self):
        """显示"你好"对话框"""
        dialog = HelloDialog(self)

if __name__ == '__main__':
    # 确保正确初始化WebEngine
    app = QApplication(sys.argv)
    
    # 创建并显示主窗口
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())

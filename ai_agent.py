import sys
import sqlite3
from PyQt5.QtWidgets import (QApplication, QMainWindow, QMenu, QMenuBar, QAction, 
                            QToolBar, QLabel, QLineEdit, QPushButton, QStatusBar,
                            QTableWidget, QTableWidgetItem, QDialog, QVBoxLayout,
                            QDateEdit, QMessageBox, QHBoxLayout, QWidget)
from PyQt5.QtCore import QUrl, QDateTime, QTimer, Qt, pyqtSignal
from PyQt5.QtWebEngineWidgets import QWebEngineView

class AIAgentMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # 设置窗口基本属性
        self.setWindowTitle("AI Agent 程序")
        self.setGeometry(100, 100, 1200, 800)
        
        # 数据库文件名
        self.db_name = 'ai_agent_data.db'
        
        # 初始化数据库
        #self.init_database()
        
        # 创建界面组件
        self.create_menu_bar()
        self.create_tool_bar()
        self.create_workspace()
        self.create_status_bar()
        
        # 显示窗口
        self.show()
    
    def init_database(self, reset=False):
        """初始化SQLite数据库，创建所需的表，reset=True时会重建数据库"""
        try:
            # 连接数据库（不存在则自动创建）
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            if reset:
                # 如果是重置操作，先删除现有表
                cursor.execute("DROP TABLE IF EXISTS official_accounts")
                cursor.execute("DROP TABLE IF EXISTS websites")
                self.update_status("数据库已重置，正在重新初始化...")
            
            # 创建公众号表
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS official_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                author TEXT,
                last_update TEXT,
                description TEXT
            )
            ''')
            
            # 创建网站表
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS websites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                name TEXT,
                category TEXT,
                last_visit TEXT
            )
            ''')
            
            # 如果是新数据库或重置后，添加测试数据
            if reset or self.is_table_empty(cursor, "official_accounts"):
                test_data = [
                    ("科技前沿", "科技编辑组", "2023-06-15", "分享最新科技动态"),
                    ("AI研究院", "人工智能实验室", "2023-06-18", "专注AI技术研究与应用"),
                    ("数据分析圈", "数据科学家联盟", "2023-06-10", "探讨数据分析最佳实践")
                ]
                cursor.executemany(
                    "INSERT INTO official_accounts (name, author, last_update, description) VALUES (?, ?, ?, ?)",
                    test_data
                )
            
            if reset or self.is_table_empty(cursor, "websites"):
                test_data = [
                    ("https://www.baidu.com", "百度", "搜索引擎", "2023-06-20"),
                    ("https://www.csdn.net", "CSDN", "技术社区", "2023-06-19"),
                    ("https://www.github.com", "GitHub", "代码托管", "2023-06-18")
                ]
                cursor.executemany(
                    "INSERT INTO websites (url, name, category, last_visit) VALUES (?, ?, ?, ?)",
                    test_data
                )
            
            conn.commit()
            conn.close()
            
            if reset:
                self.update_status("数据库已重新初始化完成")
            else:
                self.update_status("数据库初始化成功")
                
            return True
        except Exception as e:
            self.update_status(f"数据库初始化失败: {str(e)}")
            return False
    
    def is_table_empty(self, cursor, table_name):
        """检查表是否为空"""
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        return cursor.fetchone()[0] == 0
    
    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 资讯源菜单
        info_menu = menubar.addMenu('资讯源')
        
        # 公众号子菜单
        official_accounts_action = QAction('公众号', self)
        official_accounts_action.setStatusTip("查看和编辑公众号列表")
        official_accounts_action.triggered.connect(self.show_official_accounts)
        info_menu.addAction(official_accounts_action)
        
        # 网站子菜单
        websites_action = QAction('网站', self)
        websites_action.setStatusTip("查看和编辑网站列表")
        websites_action.triggered.connect(self.show_websites)
        info_menu.addAction(websites_action)
        
        # 配置菜单
        config_menu = menubar.addMenu('配置')
        
        # 数据库初始化子菜单
        db_init_action = QAction('数据库初始化', self)
        db_init_action.setStatusTip("重新初始化数据库（会清除现有数据）")
        db_init_action.triggered.connect(self.initialize_database)
        config_menu.addAction(db_init_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu('帮助')
        
        # 关于子菜单
        about_action = QAction('关于', self)
        about_action.setStatusTip("关于AI Agent程序")
        about_action.triggered.connect(self.show_about_dialog)
        help_menu.addAction(about_action)
        
        # 帮助文档子菜单
        help_doc_action = QAction('帮助文档', self)
        help_doc_action.setStatusTip("查看帮助文档")
        help_doc_action.triggered.connect(self.show_help_document)
        help_menu.addAction(help_doc_action)
    
    def initialize_database(self):
        """执行数据库初始化操作（会清除现有数据）"""
        # 确认对话框
        reply = QMessageBox.question(
            self, 
            "警告", 
            "数据库初始化将清除所有现有数据并恢复为默认状态，确定要继续吗？",
            QMessageBox.Yes | QMessageBox.No, 
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 执行初始化
            success = self.init_database(reset=True)
            if success:
                QMessageBox.information(self, "成功", "数据库已成功初始化")
                # 如果有打开的表格窗口，刷新数据
                if hasattr(self, 'official_accounts_dialog') and self.official_accounts_dialog.isVisible():
                    self.official_accounts_dialog.query_data()
                if hasattr(self, 'websites_dialog') and self.websites_dialog.isVisible():
                    self.websites_dialog.query_data()
    
    def create_tool_bar(self):
        """创建工具栏"""
        toolbar = QToolBar("主要工具")
        self.addToolBar(toolbar)
        
        # 添加日期标签
        toolbar.addWidget(QLabel("选择日期: "))
        
        # 添加日期选择控件
        self.date_selector = QDateEdit(QDateTime.currentDateTime().date())
        self.date_selector.setDisplayFormat("yyyy-MM-dd")
        self.date_selector.setCalendarPopup(True)
        toolbar.addWidget(self.date_selector)
        
        # 添加分隔符
        toolbar.addSeparator()
        
        # 添加执行按钮
        execute_btn = QPushButton("执行")
        execute_btn.setToolTip("执行选定日期的相关处理")
        execute_btn.clicked.connect(self.execute_processing)
        toolbar.addWidget(execute_btn)
    
    def execute_processing(self):
        """执行按钮点击事件处理"""
        selected_date = self.date_selector.date().toString("yyyy-MM-dd")
        self.update_status(f"开始处理 {selected_date} 的数据...")
        
        # 模拟处理过程
        QTimer.singleShot(2000, lambda: self.update_status(f"{selected_date} 的数据处理完成"))
    
    def create_workspace(self):
        """创建工作区（浏览器组件和网址输入）"""
        # 创建主布局
        main_layout = QVBoxLayout()
        
        # 创建网址输入栏
        '''
        url_layout = QHBoxLayout()
        self.url_edit = QLineEdit()
        self.url_edit.setPlaceholderText("输入网址并按回车...")
        self.url_edit.returnPressed.connect(self.navigate_to_url)
        
        go_btn = QPushButton("转到")
        go_btn.clicked.connect(self.navigate_to_url)
        
        url_layout.addWidget(self.url_edit)
        url_layout.addWidget(go_btn)
        '''
        
        # 创建浏览器组件
        self.browser = QWebEngineView()
        self.browser.setUrl(QUrl("https://www.baidu.com"))
        # 当浏览器地址变化时更新输入框
        #self.browser.urlChanged.connect(self.update_url_edit)
        
        # 添加到主布局
        #main_layout.addLayout(url_layout)
        main_layout.addWidget(self.browser)
        
        # 创建一个中心部件来容纳布局
        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
    
    def navigate_to_url(self):
        """导航到输入的URL"""
        url = self.url_edit.text()
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url
        self.browser.setUrl(QUrl(url))
        self.update_status(f"正在访问: {url}")
    
    def update_url_edit(self, qurl):
        """当浏览器地址变化时更新输入框"""
        #self.url_edit.setText(qurl.toString())
        pass
    
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # 左侧状态信息
        self.status_label = QLabel("程序就绪")
        self.status_bar.addWidget(self.status_label, 1)
        
        # 右侧时间显示
        self.time_label = QLabel()
        self.status_bar.addPermanentWidget(self.time_label)
        
        # 更新时间显示
        self.update_current_time()
        self.time_timer = QTimer(self)
        self.time_timer.timeout.connect(self.update_current_time)
        self.time_timer.start(1000)  # 每秒更新一次
    
    def update_status(self, message):
        """更新状态栏左侧的状态信息"""
        self.status_label.setText(message)
    
    def update_current_time(self):
        """更新状态栏右侧的当前时间"""
        current_time = QDateTime.currentDateTime().toString("yyyy-MM-dd HH:mm:ss")
        self.time_label.setText(current_time)
    
    def show_official_accounts(self):
        """显示公众号窗口"""
        self.official_accounts_dialog = TableEditorDialog(
            "公众号列表", 
            "official_accounts",
            self.db_name
        )
        self.official_accounts_dialog.show()
        self.official_accounts_dialog.data_updated.connect(
            lambda: self.update_status("公众号数据已更新")
        )
        self.update_status("打开公众号列表")
    
    def show_websites(self):
        """显示网站窗口"""
        self.websites_dialog = TableEditorDialog(
            "网站列表", 
            "websites",
            self.db_name
        )
        self.websites_dialog.show()
        self.websites_dialog.data_updated.connect(
            lambda: self.update_status("网站数据已更新")
        )
        self.update_status("打开网站列表")
    
    def show_about_dialog(self):
        """显示关于对话框"""
        QMessageBox.about(self, "关于 AI Agent", 
                        "AI Agent 程序\n版本: 4.0\n\n一个基于PyQt5的AI助手程序，用于信息收集和处理。")
        self.update_status("查看关于信息")
    
    def show_help_document(self):
        """显示帮助文档（在浏览器中打开）"""
        self.browser.setUrl(QUrl("https://www.baidu.com/s?wd=AI+Agent+帮助文档"))
        self.update_status("查看帮助文档")


class TableEditorDialog(QDialog):
    """带查询、添加、删除、更新按钮的表格编辑对话框"""
    data_updated = pyqtSignal()
    
    def __init__(self, title, table_name, db_name):
        super().__init__()
        self.setWindowTitle(title)
        self.table_name = table_name
        self.db_name = db_name
        self.resize(800, 600)
        
        # 创建主布局
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        # 创建表格控件
        self.table_widget = QTableWidget()
        self.table_widget.cellChanged.connect(self.on_cell_changed)
        main_layout.addWidget(self.table_widget)
        
        # 创建按钮区域
        button_widget = QWidget()
        button_layout = QHBoxLayout(button_widget)
        # 设置按钮间距
        button_layout.setSpacing(10)
        main_layout.addWidget(button_widget)
        
        # 查询按钮
        self.query_btn = QPushButton("查询")
        self.query_btn.clicked.connect(self.query_data)
        button_layout.addWidget(self.query_btn)
        
        # 添加按钮
        self.add_btn = QPushButton("添加")
        self.add_btn.clicked.connect(self.add_row)
        button_layout.addWidget(self.add_btn)
        
        # 删除按钮
        self.delete_btn = QPushButton("删除")
        self.delete_btn.clicked.connect(self.delete_row)
        button_layout.addWidget(self.delete_btn)
        
        # 更新按钮
        self.update_btn = QPushButton("更新")
        self.update_btn.clicked.connect(self.update_data)
        button_layout.addWidget(self.update_btn)
        
        # 初始化表格数据
        self.ids = []  # 存储每行对应的ID
        self.columns = []  # 存储列名
        self.modified_rows = set()  # 跟踪被修改的行
        
        # 首次加载数据
        self.query_data()
    
    def query_data(self):
        """从数据库查询数据并显示在表格中"""
        try:
            # 连接数据库
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # 获取表数据
            cursor.execute(f"SELECT * FROM {self.table_name}")
            data = cursor.fetchall()
            
            # 获取列名
            cursor.execute(f"PRAGMA table_info({self.table_name})")
            columns_info = cursor.fetchall()
            self.columns = [desc[1] for desc in columns_info]
            
            # 设置表格属性
            self.table_widget.setRowCount(len(data))
            self.table_widget.setColumnCount(len(self.columns))
            self.table_widget.setHorizontalHeaderLabels(self.columns)
            
            # 填充表格数据
            self.ids = []  # 重置ID列表
            for row_idx, row_data in enumerate(data):
                self.ids.append(row_data[0])  # 第一列是ID
                for col_idx, cell_data in enumerate(row_data):
                    item = QTableWidgetItem(str(cell_data) if cell_data is not None else "")
                    # ID列不可编辑
                    if col_idx == 0:
                        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                    item.setTextAlignment(Qt.AlignCenter)
                    self.table_widget.setItem(row_idx, col_idx, item)
            
            # 自动调整列宽
            self.table_widget.resizeColumnsToContents()
            
            # 重置修改跟踪
            self.modified_rows.clear()
            
            conn.close()
            self.parent().update_status(f"已加载 {len(data)} 条{self.windowTitle()}数据")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"查询数据失败: {str(e)}")
    
    def on_cell_changed(self, row, col):
        """单元格数据变化时记录修改的行"""
        # 忽略ID列的修改
        if col == 0:
            return
            
        # 记录修改的行
        self.modified_rows.add(row)
        
        # 视觉提示：标记修改的行
        for col_idx in range(self.table_widget.columnCount()):
            item = self.table_widget.item(row, col_idx)
            if item:
                item.setBackground(Qt.yellow)
    
    def add_row(self):
        """添加新行"""
        row_idx = self.table_widget.rowCount()
        self.table_widget.insertRow(row_idx)
        
        # 新行ID暂时为空，保存时会自动生成
        id_item = QTableWidgetItem("")
        id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)
        id_item.setTextAlignment(Qt.AlignCenter)
        self.table_widget.setItem(row_idx, 0, id_item)
        
        # 其他单元格初始化为空
        for col_idx in range(1, self.table_widget.columnCount()):
            item = QTableWidgetItem("")
            item.setTextAlignment(Qt.AlignCenter)
            self.table_widget.setItem(row_idx, col_idx, item)
        
        # 标记为修改的行
        self.modified_rows.add(row_idx)
        
        # 滚动到新行
        self.table_widget.scrollToItem(id_item)
        
        # 视觉提示：标记新行
        for col_idx in range(self.table_widget.columnCount()):
            item = self.table_widget.item(row_idx, col_idx)
            if item:
                item.setBackground(Qt.lightGray)
    
    def delete_row(self):
        """删除选中行"""
        selected_rows = set()
        for item in self.table_widget.selectedItems():
            selected_rows.add(item.row())
        
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择要删除的行")
            return
        
        # 确认删除
        reply = QMessageBox.question(self, "确认", 
                                    f"确定要删除选中的 {len(selected_rows)} 行吗？",
                                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                conn = sqlite3.connect(self.db_name)
                cursor = conn.cursor()
                
                # 按行号从大到小删除，避免索引问题
                deleted_count = 0
                for row in sorted(selected_rows, reverse=True):
                    # 检查是否是数据库中存在的行
                    if row < len(self.ids) and self.ids[row] is not None:
                        # 从数据库删除
                        cursor.execute(f"DELETE FROM {self.table_name} WHERE id = ?", 
                                      (self.ids[row],))
                        deleted_count += 1
                    
                    # 从表格删除
                    self.table_widget.removeRow(row)
                    
                    # 更新ids列表
                    if row < len(self.ids):
                        del self.ids[row]
                    
                    # 从修改记录中移除
                    if row in self.modified_rows:
                        self.modified_rows.remove(row)
                
                conn.commit()
                conn.close()
                
                QMessageBox.information(self, "成功", f"已删除 {deleted_count} 行数据")
                self.data_updated.emit()
                self.parent().update_status(f"已删除 {deleted_count} 行{self.windowTitle()}数据")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"删除失败: {str(e)}")
    
    def update_data(self):
        """将表格中的修改同步到数据库"""
        if not self.modified_rows:
            QMessageBox.information(self, "提示", "没有需要更新的内容")
            return
        
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            updated_count = 0
            inserted_count = 0
            
            # 处理每一行修改
            for row in sorted(self.modified_rows):
                # 获取ID列的值
                id_item = self.table_widget.item(row, 0)
                row_id = id_item.text() if id_item else ""
                
                # 收集行数据
                row_data = []
                valid_data = True
                for col_idx in range(1, self.table_widget.columnCount()):  # 跳过ID列
                    item = self.table_widget.item(row, col_idx)
                    value = item.text().strip() if item else ""
                    row_data.append(value)
                    # 检查非空列
                    if value == "" and self.columns[col_idx] in ["name", "url"]:
                        valid_data = False
                        break
                
                if not valid_data:
                    QMessageBox.warning(self, "数据不完整", 
                                      f"第 {row+1} 行的必填字段为空，请完善后再更新")
                    conn.close()
                    return
                
                # 判断是更新还是插入
                if row_id and row < len(self.ids) and self.ids[row] == int(row_id):
                    # 更新现有行
                    set_clause = ", ".join([f"{col} = ?" for col in self.columns[1:]])
                    query = f"UPDATE {self.table_name} SET {set_clause} WHERE id = ?"
                    cursor.execute(query, row_data + [row_id])
                    updated_count += 1
                else:
                    # 插入新行
                    columns_str = ", ".join(self.columns[1:])  # 跳过ID列
                    placeholders = ", ".join(["?"] * len(row_data))
                    query = f"INSERT INTO {self.table_name} ({columns_str}) VALUES ({placeholders})"
                    cursor.execute(query, row_data)
                    
                    # 获取新插入的ID并更新表格
                    new_id = cursor.lastrowid
                    id_item.setText(str(new_id))
                    
                    # 更新ids列表
                    if row < len(self.ids):
                        self.ids[row] = new_id
                    else:
                        self.ids.append(new_id)
                    
                    inserted_count += 1
                
                # 重置单元格背景色
                for col_idx in range(self.table_widget.columnCount()):
                    item = self.table_widget.item(row, col_idx)
                    if item:
                        item.setBackground(Qt.white)
            
            conn.commit()
            conn.close()
            
            # 清空修改记录
            self.modified_rows.clear()
            
            QMessageBox.information(self, "成功", 
                                   f"已更新 {updated_count} 行，新增 {inserted_count} 行数据")
            self.data_updated.emit()
            self.parent().update_status(
                f"{self.windowTitle()}已更新 {updated_count} 行，新增 {inserted_count} 行数据"
            )
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"更新失败: {str(e)}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 创建并显示主窗口
    window = AIAgentMainWindow()
    
    # 进入应用程序主循环
    sys.exit(app.exec_())
    
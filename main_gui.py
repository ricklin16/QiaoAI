import tkinter as tk
from tkinter import messagebox, ttk
import datetime
import calendar

class MainApplication(tk.Tk):
    def __init__(self):
        super().__init__()
        
        # 设置窗口标题和大小
        self.title("资讯管理系统")
        self.geometry("800x600")
        
        # 创建菜单栏
        self.create_menu_bar()
        
        # 创建工具栏
        self.create_tool_bar()
        
        # 创建状态栏
        self.create_status_bar()
        
        # 更新状态栏时间
        self.update_time()
    
    def create_menu_bar(self):
        """创建菜单栏"""
        self.menu_bar = tk.Menu(self)
        
        # 创建"资讯"菜单
        self.info_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.info_menu.add_command(label="查询", command=self.show_hello)
        self.info_menu.add_command(label="添加", command=self.show_hello)
        self.info_menu.add_command(label="删除", command=self.show_hello)
        self.menu_bar.add_cascade(label="资讯", menu=self.info_menu)
        
        # 创建"帮助"菜单
        self.help_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.help_menu.add_command(label="关于", command=self.show_hello)
        self.help_menu.add_command(label="使用说明", command=self.show_hello)
        self.menu_bar.add_cascade(label="帮助", menu=self.help_menu)
        
        # 设置菜单栏
        self.config(menu=self.menu_bar)
    
    def create_tool_bar(self):
        """创建工具栏"""
        self.tool_bar = ttk.Frame(self, padding="5")
        self.tool_bar.pack(side=tk.TOP, fill=tk.X)
        
        # 咨询源按钮
        ttk.Button(self.tool_bar, text="咨询源", command=self.show_hello).pack(side=tk.LEFT, padx=2)
        
        # 时间显示
        self.time_var = tk.StringVar()
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        self.time_var.set(current_time)
        ttk.Label(self.tool_bar, textvariable=self.time_var).pack(side=tk.LEFT, padx=10)
        
        # 日历选项
        ttk.Button(self.tool_bar, text="日历", command=self.show_calendar).pack(side=tk.LEFT, padx=2)
    
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = ttk.Label(self, text="", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def show_hello(self):
        """显示"你好"对话框"""
        messagebox.showinfo("提示", "你好")
    
    def show_calendar(self):
        """显示日历对话框"""
        now = datetime.datetime.now()
        year = now.year
        month = now.month
        
        # 创建日历窗口
        cal_window = tk.Toplevel(self)
        cal_window.title(f"{year}年{month}月日历")
        cal_window.geometry("300x200")
        
        # 获取当月日历
        cal_text = calendar.month(year, month)
        
        # 显示日历
        tk.Text(cal_window, height=10, width=25).insert(tk.END, cal_text)
        tk.Text(cal_window, height=10, width=25).pack(padx=10, pady=10)
    
    def update_time(self):
        """更新状态栏和工具栏的时间"""
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.status_bar.config(text=current_time)
        
        # 更新工具栏的时间
        current_time_short = datetime.datetime.now().strftime("%H:%M:%S")
        self.time_var.set(current_time_short)
        
        # 每秒更新一次
        self.after(1000, self.update_time)

if __name__ == "__main__":
    app = MainApplication()
    app.mainloop()

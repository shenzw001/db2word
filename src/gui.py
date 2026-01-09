import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import os
from main import run_export
from docx import Document  # Just to check if library exists

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("数据库表结构导出工具")
        self.root.geometry("500x550")
        
        # 变量
        self.host_var = tk.StringVar(value="127.0.0.1")
        self.port_var = tk.StringVar(value="54321")
        self.db_type_var = tk.StringVar(value="Kingbase") # Default to PostgreSQL/Kingbase
        self.db_var = tk.StringVar()
        self.user_var = tk.StringVar(value="system")
        self.pwd_var = tk.StringVar()
        self.output_var = tk.StringVar(value=os.path.join(os.getcwd(), "database_schema.docx"))

        self._init_ui()

    def _init_ui(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 表单区域
        form_frame = ttk.LabelFrame(main_frame, text="数据库连接配置", padding="10")
        form_frame.pack(fill=tk.X, pady=10)

        grid_opts = {'padx': 5, 'pady': 5, 'sticky': tk.W}

        ttk.Label(form_frame, text="数据库类型:").grid(row=0, column=0, **grid_opts)
        db_type_combo = ttk.Combobox(form_frame, textvariable=self.db_type_var, state="readonly")
        db_type_combo['values'] = ('Kingbase', 'MySQL')
        db_type_combo.grid(row=0, column=1, **grid_opts)
        db_type_combo.bind("<<ComboboxSelected>>", self._on_db_type_change)

        ttk.Label(form_frame, text="主机 IP:").grid(row=1, column=0, **grid_opts)
        ttk.Entry(form_frame, textvariable=self.host_var).grid(row=1, column=1, **grid_opts)

        ttk.Label(form_frame, text="端口:").grid(row=2, column=0, **grid_opts)
        ttk.Entry(form_frame, textvariable=self.port_var).grid(row=2, column=1, **grid_opts)

        ttk.Label(form_frame, text="数据库名:").grid(row=3, column=0, **grid_opts)
        ttk.Entry(form_frame, textvariable=self.db_var).grid(row=3, column=1, **grid_opts)

        ttk.Label(form_frame, text="用户名:").grid(row=4, column=0, **grid_opts)
        ttk.Entry(form_frame, textvariable=self.user_var).grid(row=4, column=1, **grid_opts)

        ttk.Label(form_frame, text="密码:").grid(row=5, column=0, **grid_opts)
        ttk.Entry(form_frame, textvariable=self.pwd_var, show="*").grid(row=5, column=1, **grid_opts)

        # 输出文件区域
        file_frame = ttk.LabelFrame(main_frame, text="输出设置", padding="10")
        file_frame.pack(fill=tk.X, pady=10)
        
        ttk.Entry(file_frame, textvariable=self.output_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(file_frame, text="浏览...", command=self._browse_file).pack(side=tk.RIGHT)

        # 操作区域
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=10)
        
        self.btn_run = ttk.Button(action_frame, text="开始导出 Word", command=self._start_export)
        self.btn_run.pack(fill=tk.X, ipady=5)

        # 日志区域
        log_frame = ttk.LabelFrame(main_frame, text="运行日志", padding="5")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.log_text = tk.Text(log_frame, height=10, state='disabled')
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def _browse_file(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".docx",
            filetypes=[("Word Documents", "*.docx"), ("All Files", "*.*")],
            initialfile="database_schema.docx"
        )
        if filename:
            self.output_var.set(filename)

    def _on_db_type_change(self, event):
        # Update default port based on DB type
        db_type = self.db_type_var.get()
        if db_type == 'postgresql':
            self.port_var.set("54321")
        elif db_type == 'mysql':
            self.port_var.set("3306")

    def _log(self, message):
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')

    def _start_export(self):
        # 简单校验
        if not self.db_var.get():
            messagebox.showwarning("提示", "请输入数据库名")
            return
        
        # 禁用按钮
        self.btn_run.config(state='disabled')
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')

        # 开启线程运行，避免卡死UI
        threading.Thread(target=self._run_thread, daemon=True).start()

    def _run_thread(self):
        try:
            self._log("正在启动导出任务...")
            run_export(
                host=self.host_var.get(),
                port=self.port_var.get(),
                database=self.db_var.get(),
                user=self.user_var.get(),
                password=self.pwd_var.get(),
                output_file=self.output_var.get(),
                db_type=self.db_type_var.get(),
                log_callback=self._log
            )
            messagebox.showinfo("成功", "导出成功！")
        except Exception as e:
            self._log(f"任务失败")
            messagebox.showerror("错误", f"导出失败: {str(e)}")
        finally:
            self.root.after(0, lambda: self.btn_run.config(state='normal'))

if __name__ == "__main__":
    root = tk.Tk()
    # 尝试设置图标 (可选)
    # root.iconbitmap('icon.ico') 
    app = App(root)
    root.mainloop()

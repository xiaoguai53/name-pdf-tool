#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小怪の文献命名 & 图表提取工具 👾 v6.0 Ultimate 
原生图形聚类引擎 - 专治 Elsevier 双栏/碎片矢量图/隐形三线表
"""

import os
import re
import threading
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
from io import BytesIO

import pdfplumber
import translators as ts
from docx import Document
from docx.shared import Inches


class LittleMonsterRenamer:
    """小怪文献管理工具"""

    def __init__(self, root):
        self.root = root
        self.root.title("小怪の文献管理工具 👾 v6.0 (原生图形聚类引擎)")
        self.root.geometry("900x700")
        self.root.configure(bg="#F5F7FA")

        self.folder_path = tk.StringVar()
        self.force_rename = tk.BooleanVar(value=False)
        self.colors = {"bg": "#F5F7FA", "primary": "#4CAF50", "secondary": "#FF9800", "text": "#333333"}

        self.setup_ui()
        self.log("小怪已就绪！👾 (v6.0 原生图形聚类引擎已挂载)")

    def setup_ui(self):
        header = tk.Frame(self.root, bg=self.colors["bg"], pady=15)
        header.pack(fill="x")
        tk.Label(header, text="📄 小怪の科研全能助手", font=("Microsoft YaHei UI", 16, "bold"), bg=self.colors["bg"]).pack()
        tk.Label(header, text="完美支持双栏排版 | 矢量折线图无损提取 | 三线表精准锁定", font=("Microsoft YaHei UI", 9), fg="#666666", bg=self.colors["bg"]).pack()

        control = tk.Frame(self.root, bg="white", padx=20, pady=20)
        control.pack(fill="x", padx=20, pady=5)

        row1 = tk.Frame(control, bg="white")
        row1.pack(fill="x", pady=5)
        tk.Label(row1, text="工作目录:", bg="white").pack(side="left")
        tk.Entry(row1, textvariable=self.folder_path, bg="#F0F0F0", relief="flat", width=45).pack(side="left", padx=10, fill="x", expand=True)
        tk.Button(row1, text="📂 选择", command=self.select_folder, bg="#2196F3", fg="white", relief="flat", padx=10).pack(side="left")

        tk.Checkbutton(control, text="强制重命名 (覆盖已有)", variable=self.force_rename, bg="white", fg="#FF5722").pack(anchor="w", pady=5)

        btn_frame = tk.Frame(control, bg="white", pady=10)
        btn_frame.pack(fill="x")
        self.btn_rename = tk.Button(btn_frame, text="🚀 批量重命名", command=self.start_rename_thread, bg=self.colors["primary"], fg="white", font=("Microsoft YaHei UI", 11, "bold"), relief="flat", pady=8)
        self.btn_rename.pack(side="left", padx=10, expand=True, fill="x")

        self.btn_extract = tk.Button(btn_frame, text="📸 图表提取", command=self.start_extract_thread, bg=self.colors["secondary"], fg="white", font=("Microsoft YaHei UI", 11, "bold"), relief="flat", pady=8)
        self.btn_extract.pack(side="right", padx=10, expand=True, fill="x")

        log_frame = tk.Frame(self.root, bg=self.colors["bg"], padx=20, pady=10)
        log_frame.pack(fill="both", expand=True)
        self.log_box = scrolledtext.ScrolledText(log_frame, font=("Consolas", 9), bg="white", relief="flat", padx=10, pady=10)
        self.log_box.pack(fill="both", expand=True)
        self.log_box.tag_config("info", foreground="#2196F3")
        self.log_box.tag_config("success", foreground="#4CAF50")
        self.log_box.tag_config("error", foreground="#F44336")
        self.log_box.tag_config("highlight", foreground="#FF9800", font=("Consolas", 9, "bold"))

    def log(self, msg, tag="info"):
        self.log_box.config(state='normal')
        self.log_box.insert(tk.END, f"👾 {msg}\n", tag)
        self.log_box.see(tk.END)
        self.log_box.config(state='disabled')

    def select_folder(self):
        path = filedialog.askdirectory()
        if path: self.folder_path.set(path)

    def toggle_buttons(self, state):
        enabled = state == "normal"
        self.btn_rename.config(state=state, bg=self.colors["primary"] if enabled else "#B0BEC5")
        self.btn_extract.config(state=state, bg=self.colors["secondary"] if enabled else "#B0BEC5")

    # ==================== 批量重命名 (保留原有功能) ====================
    def start_rename_thread(self):
        path = self.folder_path.get()
        if not path or not os.path.exists(path):
            messagebox.showwarning("提示", "请先选择文件夹！")
            return
        self.toggle_buttons("disabled")
        threading.Thread(target=self.process_rename, args=(path,), daemon=True).start()

    def process_rename(self, target_folder):
        self.log("开始批量重命名...", "highlight")
        files = [f for f in os.listdir(target_folder) if f.lower().endswith('.pdf')]
        success, skipped = 0, 0
        is_force = self.force_rename.get()

        for idx, filename in enumerate(files):
            if re.match(r'^(C|CE|RE) (模拟|实验) .+\d{4}(_.*)?\.pdf$', filename) and not is_force:
                skipped += 1
                continue
            try:
                full_path = os.path.join(

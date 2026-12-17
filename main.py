#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小怪の文献命名工具
v6.1 只补年份：已有中文标题的 PDF 只在文件名末尾补出版年份。
"""

import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

from yearfill import fill_missing_years


class LittleMonsterRenamer:
    """小怪文献管理工具"""

    def __init__(self, root):
        self.root = root
        self.root.title("小怪の文献管理工具  v6.1（只补年份）")
        self.root.geometry("900x700")
        self.root.configure(bg="#F5F7FA")

        self.folder_path = tk.StringVar()
        self.dry_run = tk.BooleanVar(value=False)
        self.colors = {"bg": "#F5F7FA", "primary": "#4CAF50", "secondary": "#90A4AE", "text": "#333333"}

        self.setup_ui()
        self.log("小怪已就绪。这次只给缺年份的 PDF 补出版年份，不改标题。")

    def setup_ui(self):
        header = tk.Frame(self.root, bg=self.colors["bg"], pady=15)
        header.pack(fill="x")
        tk.Label(header, text="小怪の科研全能助手", font=("Microsoft YaHei UI", 16, "bold"), bg=self.colors["bg"]).pack()
        tk.Label(
            header,
            text="只补出版年份 | 不翻译、不改成模拟/实验 | 不进入子文件夹",
            font=("Microsoft YaHei UI", 9),
            fg="#666666",
            bg=self.colors["bg"],
        ).pack()

        control = tk.Frame(self.root, bg="white", padx=20, pady=20)
        control.pack(fill="x", padx=20, pady=5)

        row1 = tk.Frame(control, bg="white")
        row1.pack(fill="x", pady=5)
        tk.Label(row1, text="工作目录:", bg="white").pack(side="left")
        tk.Entry(row1, textvariable=self.folder_path, bg="#F0F0F0", relief="flat", width=45).pack(side="left", padx=10, fill="x", expand=True)
        tk.Button(row1, text="选择", command=self.select_folder, bg="#2196F3", fg="white", relief="flat", padx=10).pack(side="left")

        tk.Checkbutton(control, text="只预览，不改文件名", variable=self.dry_run, bg="white").pack(anchor="w", pady=5)

        btn_frame = tk.Frame(control, bg="white", pady=10)
        btn_frame.pack(fill="x")
        self.btn_rename = tk.Button(
            btn_frame,
            text="只补年份",
            command=self.start_rename_thread,
            bg=self.colors["primary"],
            fg="white",
            font=("Microsoft YaHei UI", 11, "bold"),
            relief="flat",
            pady=8,
        )
        self.btn_rename.pack(side="left", padx=10, expand=True, fill="x")

        self.btn_extract = tk.Button(
            btn_frame,
            text="图表提取（这次未恢复）",
            command=self.explain_extract,
            bg=self.colors["secondary"],
            fg="white",
            font=("Microsoft YaHei UI", 11, "bold"),
            relief="flat",
            pady=8,
        )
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
        def write():
            self.log_box.config(state="normal")
            self.log_box.insert(tk.END, f"{msg}\n", tag)
            self.log_box.see(tk.END)
            self.log_box.config(state="disabled")

        self.root.after(0, write)

    def select_folder(self):
        path = filedialog.askdirectory()
        if path:
            self.folder_path.set(path)

    def explain_extract(self):
        messagebox.showinfo(
            "图表提取",
            "已发布的 main.py 在图表提取函数处就截断了，仓库里没有可运行的提取代码。这次维护只补上了年份，没有重写图表提取。",
        )

    def toggle_buttons(self, state):
        enabled = state == "normal"
        self.btn_rename.config(state=state, bg=self.colors["primary"] if enabled else "#B0BEC5")

    def start_rename_thread(self):
        path = self.folder_path.get()
        if not path or not os.path.isdir(path):
            messagebox.showwarning("提示", "请先选择文件夹。")
            return
        self.toggle_buttons("disabled")
        threading.Thread(target=self.process_rename, args=(path,), daemon=True).start()

    def process_rename(self, target_folder):
        dry_run = self.dry_run.get()
        self.log("开始检查缺年份的 PDF…" + ("（只预览）" if dry_run else ""), "highlight")
        try:
            result = fill_missing_years(target_folder, dry_run=dry_run)
        except Exception as exc:
            self.log(f"没有完成：{exc}", "error")
            self.root.after(0, lambda: self.toggle_buttons("normal"))
            return

        verb = "将补" if dry_run else "已补"
        for old, new, reason in result.renamed:
            self.log(f"{verb}: {old}  →  {new} （{reason}）", "success")
        for name, reason in result.missed:
            self.log(f"未改: {name} （{reason}）", "error")
        self.log(
            f"完成。{verb} {len(result.renamed)} 个，未改 {len(result.missed)} 个，"
            f"已有年份跳过 {len(result.skipped)} 个。",
            "highlight",
        )
        self.root.after(0, lambda: self.toggle_buttons("normal"))


def run_cli(argv):
    dry_run = "--dry-run" in argv
    if "--fill" not in argv:
        return False
    index = argv.index("--fill")
    if index + 1 >= len(argv):
        print("用法: python main.py --fill 文件夹 [--dry-run]")
        return True
    folder = argv[index + 1]
    if not os.path.isdir(folder):
        print(f"找不到文件夹: {folder}")
        return True
    result = fill_missing_years(folder, dry_run=dry_run)
    verb = "将补" if dry_run else "已补"
    for old, new, reason in result.renamed:
        print(f"{verb}: {old} -> {new} ({reason})")
    for name, reason in result.missed:
        print(f"未改: {name} ({reason})")
    print(f"{verb} {len(result.renamed)} 个，未改 {len(result.missed)} 个，已有年份跳过 {len(result.skipped)} 个。")
    return True


def main():
    if run_cli(sys.argv[1:]):
        return
    root = tk.Tk()
    LittleMonsterRenamer(root)
    root.mainloop()


if __name__ == "__main__":
    main()

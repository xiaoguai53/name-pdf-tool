# Little Monster PDF Tool

给已经命名的 PDF 补上缺失的出版年份。只改当前文件夹里的文件名，不改标题，也不进入子文件夹。

## Quick Start

### Windows Users (Recommended)
Double-click `启动工具.bat` to run!

### Manual Installation

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

   Or run `install.bat`

2. **Run Program**
   ```bash
   python main.py
   ```

## 只补年份

出版年份只从前两页正文里取，按这个顺序：

- `文章编号：0258-8013 (2010)`、`《工业控制计算机》2009年`、`2022 年 第 67卷`
- `Vol.30 No.23 Aug.15, 2010`、`科学通报,2022`、`Chin Sci Bull, 2022`
- 页眉里的 `j.issn.….2021.11`、`Fuel 368 (2024)`、`Feb. 2025`

不使用 PDF 创建时间，也不使用收稿日期、修回、接受、网络版发表、Available online。同一页上正式刊期和网络版日期同时出现时，用正式刊期。两个年份得分相同则不改名，并在日志里写出来。

文件名里已经有独立的四位年份就跳过。`20XX` 会换成读到的年份。出版商文件名里夹着的数字（例如 `S0306261920317396`）不当成年份。目标文件名已经存在时不覆盖。

命令行预览：

```bash
python main.py --fill "C:\文件夹" --dry-run
```

去掉 `--dry-run` 才会改名。

## 图表提取

以前公开发布的 `main.py` 在重命名函数中途截断，图表提取的代码不在仓库里。v6.1 没有重写这部分，窗口里的对应按钮只会说明这一点。

## Dependencies

- pdfplumber：读取 PDF 正文

## Notes

扫描件如果抽不出文字，文件名保持原样，日志里会写「正文没有可提取的文字」。需要 Python 3.7 以上。

## Version

v6.1：只补出版年份。

## File Description

- `main.py`：窗口和命令行
- `yearfill.py`：从刊头读取年份并生成新文件名
- `tests/test_yearfill.py`：卫东 2010、褚磊民 2009、刘丽娜 2022 这几条规则
- `requirements.txt`
- `启动工具.bat`
- `install.bat`

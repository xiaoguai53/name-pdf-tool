# Little Monster PDF Tool 👾

Research paper batch rename and chart extraction tool - Integrated optimized version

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

## Features

### 📚 Batch Rename
- Auto-identify paper type: C(Chinese) / CE(Chinese English) / RE(Foreign English)
- Smart classification: Simulation / Experiment
- Auto-extract publication year
- Auto-translate foreign paper titles
- Duplicate name prevention

### 📸 Smart Chart Extraction (Enhanced v3)
- **Tables**: 
  - Auto-extract with caption/title from above
  - Filter out header/footer content (www., nature, doi, etc.)
  - Smart caption detection (closest 3 lines to table)
- **Figures**: 
  - **Smart region detection**: Find blank areas above caption
  - **Subfigure support**: Handle (a), (b), (c) labels correctly
  - **Header detection**: Automatically skip page headers
  - **Overlap prevention**: Avoid duplicate extraction
  - Height validation (100px - 50% of page height)
  - Horizontal margin cropping (8% each side)
  - Detailed region logging (top-bottom coordinates)
- Support multiple formats: Fig.1, Figure 2, 图1, Fig.1.1, etc.
- Generate Word summary with statistics
- High-resolution screenshots (200 DPI)
- Detailed extraction log

## Usage

### Batch Rename
1. Select folder containing PDF files
2. (Optional) Check "Force Rename"
3. Click "批量重命名" button
4. Check logs for progress

### Chart Extraction
1. Click "图表提取" button
2. Select a single PDF file
3. Wait for processing
4. Word document saved next to original file

## Naming Format

```
[Type] [Method] [Title] [Year].pdf
```

Examples:
- `C 模拟 燃料电池性能 2024.pdf`
- `RE 实验 质子交换膜 2023.pdf`

## Dependencies

- pdfplumber - PDF content extraction
- translators - Online translation
- python-docx - Word document generation
- urllib3==2.0.7 - Fixed version for compatibility

## Troubleshooting

### Common Issues

**Issue: Import error with urllib3.exceptions**
```
ModuleNotFoundError: No module named 'urllib3.exceptions'
```
**Solution:**
```bash
pip uninstall -y urllib3
pip install urllib3==2.0.7
```

**Issue: Program won't start**
- Ensure Python 3.7+ is installed
- Run `启动工具.bat` to auto-install dependencies
- Check if all dependencies are installed

**Issue: Translation not working**
- Requires network connection
- Uses Bing Translation API

## Notes

- Only works with text-extractable PDFs (not scanned)
- Translation requires internet connection
- Chart extraction may take tens of seconds

## Version

v5.0 Ultimate - Integrated optimized clean version

## File Description

- `main.py` - Main program
- `requirements.txt` - Dependency list
- `README.md` - Documentation
- `启动工具.bat` - Windows quick start (Recommended)
- `install.bat` - Windows dependency installation

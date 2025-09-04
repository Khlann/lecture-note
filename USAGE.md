# 课堂笔记整理工具使用说明

## 项目简介

这是一个用于整理课堂录音笔记的自动化工具，能够根据录音文件的时间信息自动匹配对应的课程，并将文件按课程分类整理到指定目录。

## 功能特性

- ✅ 自动解析录音文件名中的时间信息
- ✅ 根据课程时间表自动匹配课程
- ✅ 按课程分类整理文件（txt和wav文件）
- ✅ 自动创建规范的目录结构
- ✅ 以append形式添加文件，不覆盖原有文件
- ✅ 自动清理源目录
- ✅ 完整的日志记录
- ✅ 为AI总结功能预留接口

## 课程时间表

| 课程名称 | 时间 | 星期 |
|---------|------|------|
| DASE7503 Robotic system integration | 10:00-12:50 | 周四 |
| DASE7507-1A Frontiers in robotics and intelligent systems | 15:00-17:50 | 周四 |
| DASE7501-1A Robot modelling, planning and control | 19:00-21:50 | 周四 |
| DASE7137-1A Virtual reality and applications | 15:00-17:50 | 周五 |
| CIVL7023 Industrialized construction with automation and robotics | 19:00-21:20 | 周五 |

## 文件结构

### 源文件结构
```
/Users/kangkanghaolan/Downloads/
├── 2025_09_04_10_25_内录_会议模式_录音_1/
│   ├── 2025_09_04_10_25_内录_会议模式_录音_1.txt
│   └── 2025_09_04_10_25_内录_会议模式_录音_1.wav
└── 2025_09_04_11_23_内录_会议模式_录音/
    ├── 2025_09_04_11_23_内录_会议模式_录音.txt
    └── 2025_09_04_11_23_内录_会议模式_录音.wav
```

### 目标文件结构
```
/Users/kangkanghaolan/Documents/HKU/lecture_note/
├── DASE7503 Robotic system integration/
│   ├── summary
│   └── raw_data/
│       ├── txt/
│       │   ├── 2025_09_04_10_25_内录_会议模式_录音_1.txt
│       │   └── ...
│       └── wav/
│           ├── 2025_09_04_10_25_内录_会议模式_录音_1.wav
│           └── ...
├── DASE7507-1A Frontiers in robotics and intelligent systems/
│   └── ...
└── ...
```

## 使用方法

### 1. 基本使用

```bash
# 进入项目目录
cd /Users/kangkanghaolan/Documents/code/lecture_note

# 运行整理工具
python main.py
```

### 2. 测试功能

```bash
# 运行测试脚本
python test_organizer.py
```

### 3. 配置修改

如需修改路径或课程时间，请编辑 `config.py` 文件：

```python
# 修改源文件路径
SOURCE_PATH = Path("/your/source/path")

# 修改目标路径
TARGET_PATH = Path("/your/target/path")

# 修改课程时间表
COURSE_SCHEDULE = {
    "课程名称": {
        "day": "星期",
        "time": "时间范围"
    }
}
```

## 工作原理

1. **扫描源目录**: 扫描 `/Users/kangkanghaolan/Downloads` 目录下的所有录音文件夹
2. **解析时间信息**: 从文件夹名中提取日期时间（格式：YYYY_MM_DD_HH_MM）
3. **匹配课程**: 根据时间和星期匹配对应的课程
4. **创建目录结构**: 在目标路径下按课程创建规范的目录结构
5. **移动文件**: 将txt和wav文件移动到对应的课程目录
6. **清理源目录**: 删除已处理的录音文件夹

## 日志记录

程序运行时会生成详细的日志文件 `lecture_organizer.log`，包含：
- 文件处理过程
- 错误信息
- 操作结果统计

## 错误处理

- 如果文件名无法解析时间，会跳过该文件夹
- 如果时间无法匹配课程，会记录警告
- 如果目标文件已存在，会自动添加时间戳避免覆盖
- 所有错误都会记录到日志文件中

## 未来功能

项目已为以下功能预留接口：
- AI自动总结课程内容
- 支持更多音频格式
- 支持更多文本格式
- 课程内容分析

## 注意事项

1. 运行前请确保源目录存在且包含录音文件
2. 程序会移动文件，请确保有足够的磁盘空间
3. 建议先运行测试脚本验证功能
4. 程序运行时会自动清理源目录，请确保重要文件已备份

## 故障排除

### 常见问题

1. **源目录不存在**
   - 检查 `/Users/kangkanghaolan/Downloads` 是否存在
   - 修改 `config.py` 中的 `SOURCE_PATH`

2. **无法创建目标目录**
   - 检查目标路径的权限
   - 确保有足够的磁盘空间

3. **文件匹配失败**
   - 检查录音文件夹名称格式是否正确
   - 检查课程时间配置是否正确

4. **权限错误**
   - 确保对源目录和目标目录有读写权限
   - 在macOS上可能需要授权终端访问文件

### 调试模式

修改 `config.py` 中的日志级别：

```python
LOG_LEVEL = "DEBUG"  # 更详细的日志信息
```

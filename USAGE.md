# 课堂笔记整理工具使用说明

## 项目简介

这是一个用于整理课堂录音笔记的自动化工具，能够根据录音文件的时间信息自动匹配对应的课程，并将文件按课程分类整理到指定目录。

## 功能特性

### 基础功能
- ✅ 自动解析录音文件名中的时间信息
- ✅ 根据课程时间表自动匹配课程
- ✅ 按课程分类整理文件（txt和wav文件）
- ✅ 自动创建规范的目录结构
- ✅ 以append形式添加文件，不覆盖原有文件
- ✅ 自动清理源目录
- ✅ 完整的日志记录

### AI功能
- ✅ 智能课程总结生成
- ✅ 英文内容自动翻译为中文
- ✅ 长文本分块处理（支持3小时课程）
- ✅ 多文件内容智能拼接
- ✅ 可自定义Prompt模板
- ✅ 支持GPT-4o模型
- ✅ 完整的配置管理
- ✅ 按时间区分子文件（支持多次课程）
- ✅ 断点续存功能（网络中断后继续处理）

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
│   ├── DASE7503 Robotic system integration_2025_01_09_summary.md    # 2025-01-09课程总结
│   ├── DASE7503 Robotic system integration_2025_01_09_translation.md # 2025-01-09课程翻译
│   ├── DASE7503 Robotic system integration_2025_01_16_summary.md    # 2025-01-16课程总结
│   ├── DASE7503 Robotic system integration_2025_01_16_translation.md # 2025-01-16课程翻译
│   ├── DASE7503 Robotic system integration_processing_status.json   # 处理状态文件
│   └── raw_data/
│       ├── txt/
│       │   ├── 2025_01_09_10_25_内录_会议模式_录音_1.txt
│       │   ├── 2025_01_16_10_25_内录_会议模式_录音_1.txt
│       │   └── ...
│       └── wav/
│           ├── 2025_01_09_10_25_内录_会议模式_录音_1.wav
│           ├── 2025_01_16_10_25_内录_会议模式_录音_1.wav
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

# 运行主程序（推荐）
python run.py

# 或直接运行整理工具
python main.py
```

### 2. AI功能使用

```bash
# 运行AI处理器
python ai_processor.py

# 或通过主程序选择"AI处理课程"选项
python run.py
```

### 3. 测试功能

```bash
# 运行基础功能测试
python test_organizer.py

# 运行AI功能测试
python test_ai.py

# 运行新功能测试
python test_new_features.py
```

### 4. 配置修改

#### 基础配置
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

#### AI配置
AI相关配置在 `ai_config.json` 文件中管理：

```json
{
  "api": {
    "base_url": "https://az.gptplus5.com/v1",
    "api_key": "your-api-key-here",
    "model": "gpt-4o",
    "max_tokens": 4000
  },
  "text_processing": {
    "chunk_size": 8000,
    "chunk_overlap": 200
  }
}
```

#### 环境变量配置
也可以通过环境变量设置：

```bash
export OPENAI_API_KEY="your-api-key-here"
export OPENAI_BASE_URL="https://az.gptplus5.com/v1"
export OPENAI_MODEL="gpt-4o"
```

## 工作原理

### 基础整理流程
1. **扫描源目录**: 扫描 `/Users/kangkanghaolan/Downloads` 目录下的所有录音文件夹
2. **解析时间信息**: 从文件夹名中提取日期时间（格式：YYYY_MM_DD_HH_MM）
3. **匹配课程**: 根据时间和星期匹配对应的课程
4. **创建目录结构**: 在目标路径下按课程创建规范的目录结构
5. **移动文件**: 将txt和wav文件移动到对应的课程目录
6. **清理源目录**: 删除已处理的录音文件夹

### AI处理流程
1. **文本收集**: 收集课程目录下所有txt文件的内容
2. **内容拼接**: 将多个txt文件的内容按逻辑顺序拼接
3. **文本分块**: 将长文本分割为适合AI处理的块（支持3小时课程）
4. **AI处理**: 
   - 使用GPT-4o生成结构化课程总结
   - 将英文内容翻译为中文
5. **结果保存**: 将总结和翻译保存为markdown文件（按时间区分）
6. **状态跟踪**: 记录处理状态，支持断点续存
7. **错误处理**: 处理API调用失败和文本过长的情况

### 新功能特性

#### 按时间区分子文件
- **文件命名**: 文件名包含课程日期，如 `课程名_2025_01_09_summary.md`
- **多次课程**: 支持同一课程多次上课的不同总结和翻译
- **自动识别**: 从txt文件名中自动提取课程日期
- **状态文件**: 每个课程生成处理状态JSON文件

#### 断点续存功能
- **状态跟踪**: 实时记录处理进度和状态
- **自动恢复**: 网络中断后自动检测未完成的处理
- **错误重试**: 支持失败任务的重试机制
- **进度保存**: 处理状态持久化存储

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

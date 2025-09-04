# 配置模板指南

## 快速配置步骤

### 1. 配置路径信息
编辑 `src/config/config.py` 文件，修改以下路径：

```python
# 路径配置 - 请根据您的实际路径修改
SOURCE_PATH = Path("/path/to/your/downloads")  # 修改为您的下载目录
TARGET_PATH = Path("/path/to/your/lecture_notes")  # 修改为您的笔记存储目录
```

### 2. 配置API密钥
编辑 `src/config/ai_config.json` 文件，设置您的API密钥：

```json
{
  "api": {
    "api_key": "YOUR_API_KEY_HERE",
    "base_url": "https://your-api-endpoint.com/v1",
    "model": "gpt-4o"
  }
}
```

### 3. 配置课程时间表
编辑 `src/config/config.py` 文件，修改 `COURSE_SCHEDULE` 字典：

```python
COURSE_SCHEDULE = {
    "课程名称1": {
        "day": "周一",
        "time": "09:00-11:00",
        "description": "课程描述"
    },
    "课程名称2": {
        "day": "周三", 
        "time": "14:00-16:00",
        "description": "课程描述"
    }
    # 添加更多课程...
}
```

## 配置说明

### 时间格式要求
- **星期**: 周一、周二、周三、周四、周五、周六、周日
- **时间**: HH:MM-HH:MM 格式，如 "09:00-11:00"

### 文件名格式要求
录音文件夹名称需要包含时间信息，格式为：
`YYYY_MM_DD_HH_MM_其他信息`

例如：`2025_09_04_10_25_内录_会议模式_录音_1`

### 目录结构
程序会自动创建以下目录结构：
```
目标目录/
├── 课程名称1/
│   ├── summary/          # 总结文件目录
│   └── raw_data/         # 原始文件目录
│       ├── txt/          # 文本文件
│       └── wav/          # 音频文件
└── 课程名称2/
    └── ...
```

## 常见问题

### Q: 如何添加新课程？
A: 在 `COURSE_SCHEDULE` 字典中添加新的课程条目即可。

### Q: 如何修改课程时间？
A: 直接修改对应课程的 `day` 和 `time` 字段。

### Q: API密钥在哪里获取？
A: 根据您使用的API服务提供商获取相应的API密钥。

### Q: 程序无法识别我的录音文件？
A: 请检查文件名格式是否符合 `YYYY_MM_DD_HH_MM_其他信息` 的要求。

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置文件
包含项目的各种配置参数
"""

import os
from pathlib import Path

class Config:
    """项目配置类"""
    
    # 路径配置 - 请根据您的实际路径修改
    SOURCE_PATH = Path("/path/to/your/downloads")  # 修改为您的下载目录
    TARGET_PATH = Path("/path/to/your/lecture_notes")  # 修改为您的笔记存储目录
    
    # 日志配置
    LOG_LEVEL = "INFO"
    LOG_FILE = "lecture_organizer.log"
    LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"
    
    # 文件类型配置
    SUPPORTED_AUDIO_FORMATS = ['.wav', '.mp3', '.m4a']
    SUPPORTED_TEXT_FORMATS = ['.txt', '.doc', '.docx']
    
    # 课程时间配置 - 请根据您的实际课程表修改
    COURSE_SCHEDULE = {
        "CS101 Introduction to Computer Science": {
            "day": "周一",
            "time": "09:00-11:00",
            "description": "计算机科学导论"
        },
        "MATH201 Linear Algebra": {
            "day": "周一", 
            "time": "14:00-16:00",
            "description": "线性代数"
        },
        "PHYS301 Quantum Physics": {
            "day": "周三",
            "time": "10:00-12:00",
            "description": "量子物理学"
        },
        "ENG401 Advanced English": {
            "day": "周五",
            "time": "15:00-17:00",
            "description": "高级英语"
        },
        "ART501 Digital Design": {
            "day": "周五",
            "time": "19:00-21:00",
            "description": "数字设计"
        }
    }
    
    # 星期映射
    WEEKDAY_MAP = {
        "周一": 0, "周二": 1, "周三": 2, "周四": 3, 
        "周五": 4, "周六": 5, "周日": 6
    }
    
    # 文件名模式
    FILENAME_PATTERN = r'(\d{4})_(\d{2})_(\d{2})_(\d{2})_(\d{2})'
    
    # 目录结构
    DIRECTORY_STRUCTURE = {
        "raw_data": {
            "txt": "文本文件目录",
            "wav": "音频文件目录"
        },
        "summary": "课程总结文件"
    }
    
    @classmethod
    def get_course_by_day_time(cls, day: str, time: str) -> str:
        """根据星期和时间获取课程名称"""
        for course_name, schedule in cls.COURSE_SCHEDULE.items():
            if schedule["day"] == day and schedule["time"] == time:
                return course_name
        return None
    
    @classmethod
    def validate_paths(cls) -> bool:
        """验证路径配置"""
        if not cls.SOURCE_PATH.exists():
            print(f"❌ 源路径不存在: {cls.SOURCE_PATH}")
            return False
        
        # 确保目标路径可以创建
        try:
            cls.TARGET_PATH.mkdir(parents=True, exist_ok=True)
            print(f"✅ 目标路径已准备: {cls.TARGET_PATH}")
            return True
        except Exception as e:
            print(f"❌ 无法创建目标路径: {e}")
            return False

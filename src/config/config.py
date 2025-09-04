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
    
    # 路径配置
    SOURCE_PATH = Path("/Users/kangkanghaolan/Downloads")
    TARGET_PATH = Path("/Users/kangkanghaolan/Documents/HKU/lecture_note")
    
    # 日志配置
    LOG_LEVEL = "INFO"
    LOG_FILE = "lecture_organizer.log"
    LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"
    
    # 文件类型配置
    SUPPORTED_AUDIO_FORMATS = ['.wav', '.mp3', '.m4a']
    SUPPORTED_TEXT_FORMATS = ['.txt', '.doc', '.docx']
    
    # 课程时间配置
    COURSE_SCHEDULE = {
        "DASE7503 Robotic system integration": {
            "day": "周四",
            "time": "10:00-12:50",
            "description": "机器人系统集成"
        },
        "DASE7507-1A Frontiers in robotics and intelligent systems": {
            "day": "周四", 
            "time": "15:00-17:50",
            "description": "机器人学与智能系统前沿"
        },
        "DASE7501-1A Robot modelling, planning and control": {
            "day": "周四",
            "time": "19:00-21:50",
            "description": "机器人建模、规划与控制"
        },
        "DASE7137-1A Virtual reality and applications": {
            "day": "周五",
            "time": "15:00-17:50",
            "description": "虚拟现实与应用"
        },
        "CIVL7023 Industrialized construction with automation and robotics": {
            "day": "周五",
            "time": "19:00-21:20",
            "description": "自动化与机器人工业化建设"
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

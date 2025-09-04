#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
课堂笔记整理工具
用于将录音笔存储的文件进行归类整理
"""

import os
import shutil
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('lecture_organizer.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class LectureOrganizer:
    """课堂笔记整理器"""
    
    def __init__(self):
        # 源文件路径
        self.source_path = Path("/Users/kangkanghaolan/Downloads")
        # 目标存储路径
        self.target_path = Path("/Users/kangkanghaolan/Documents/HKU/lecture_note")
        
        # 课程时间配置
        self.course_schedule = {
            "DASE7503 Robotic system integration": {
                "day": "周四",
                "time": "10:00-12:50"
            },
            "DASE7507-1A Frontiers in robotics and intelligent systems": {
                "day": "周四", 
                "time": "15:00-17:50"
            },
            "DASE7501-1A Robot modelling, planning and control": {
                "day": "周四",
                "time": "19:00-21:50"
            },
            "DASE7137-1A Virtual reality and applications": {
                "day": "周五",
                "time": "15:00-17:50"
            },
            "CIVL7023 Industrialized construction with automation and robotics": {
                "day": "周五",
                "time": "19:00-21:20"
            }
        }
        
        # 星期映射
        self.weekday_map = {
            "周一": 0, "周二": 1, "周三": 2, "周四": 3, "周五": 4, "周六": 5, "周日": 6
        }
    
    def parse_filename_datetime(self, filename: str) -> Optional[datetime]:
        """
        从文件名中解析日期时间
        文件名格式: 2025_09_04_10_25_内录_会议模式_录音_1
        """
        try:
            # 提取日期时间部分
            pattern = r'(\d{4})_(\d{2})_(\d{2})_(\d{2})_(\d{2})'
            match = re.search(pattern, filename)
            
            if match:
                year, month, day, hour, minute = map(int, match.groups())
                return datetime(year, month, day, hour, minute)
        except Exception as e:
            logger.error(f"解析文件名时间失败: {filename}, 错误: {e}")
        
        return None
    
    def get_weekday_from_datetime(self, dt: datetime) -> str:
        """从datetime对象获取中文星期"""
        weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        return weekdays[dt.weekday()]
    
    def match_course_by_time(self, dt: datetime) -> Optional[str]:
        """
        根据时间匹配课程
        返回匹配的课程名称，如果没有匹配则返回None
        """
        weekday = self.get_weekday_from_datetime(dt)
        time_str = dt.strftime("%H:%M")
        
        for course_name, schedule in self.course_schedule.items():
            if schedule["day"] == weekday:
                # 解析课程时间范围
                time_range = schedule["time"]
                if "-" in time_range:
                    start_time, end_time = time_range.split("-")
                    # 确保时间在课程时间范围内
                    if start_time <= time_str <= end_time:
                        return course_name
        
        return None
    
    def create_course_directory(self, course_name: str) -> Path:
        """创建课程目录结构"""
        course_dir = self.target_path / course_name
        raw_data_dir = course_dir / "raw_data"
        txt_dir = raw_data_dir / "txt"
        wav_dir = raw_data_dir / "wav"
        
        # 创建目录
        for directory in [course_dir, raw_data_dir, txt_dir, wav_dir]:
            directory.mkdir(parents=True, exist_ok=True)
        
        # 创建summary文件（暂时为空）
        summary_file = course_dir / "summary"
        if not summary_file.exists():
            summary_file.touch()
        
        return course_dir
    
    def move_files(self, source_files: List[Path], course_name: str) -> bool:
        """
        移动文件到对应课程目录
        以append形式添加，不删除原有文件
        """
        try:
            course_dir = self.create_course_directory(course_name)
            txt_dir = course_dir / "raw_data" / "txt"
            wav_dir = course_dir / "raw_data" / "wav"
            
            for file_path in source_files:
                if file_path.suffix.lower() == '.txt':
                    target_path = txt_dir / file_path.name
                elif file_path.suffix.lower() == '.wav':
                    target_path = wav_dir / file_path.name
                else:
                    continue
                
                # 如果目标文件已存在，添加时间戳避免覆盖
                if target_path.exists():
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    name_parts = target_path.stem, timestamp, target_path.suffix
                    target_path = target_path.parent / f"{name_parts[0]}_{name_parts[1]}{name_parts[2]}"
                
                shutil.move(str(file_path), str(target_path))
                logger.info(f"移动文件: {file_path.name} -> {target_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"移动文件失败: {e}")
            return False
    
    def clean_source_directory(self, source_dir: Path) -> bool:
        """清理源目录"""
        try:
            if source_dir.exists() and source_dir.is_dir():
                shutil.rmtree(source_dir)
                logger.info(f"已清理源目录: {source_dir}")
                return True
        except Exception as e:
            logger.error(f"清理源目录失败: {e}")
        
        return False
    
    def scan_and_organize(self) -> Dict[str, List[Path]]:
        """
        扫描源目录并整理文件
        返回按课程分组的文件列表
        """
        organized_files = {}
        
        if not self.source_path.exists():
            logger.error(f"源目录不存在: {self.source_path}")
            return organized_files
        
        # 扫描所有录音文件夹
        for item in self.source_path.iterdir():
            if item.is_dir() and "录音" in item.name:
                logger.info(f"处理录音文件夹: {item.name}")
                
                # 解析文件夹名中的时间
                folder_dt = self.parse_filename_datetime(item.name)
                if not folder_dt:
                    logger.warning(f"无法解析文件夹时间: {item.name}")
                    continue
                
                # 匹配课程
                course_name = self.match_course_by_time(folder_dt)
                if not course_name:
                    logger.warning(f"未找到匹配的课程: {item.name} ({folder_dt})")
                    continue
                
                # 收集文件夹中的文件
                files_in_folder = []
                for file_path in item.iterdir():
                    if file_path.is_file() and file_path.suffix.lower() in ['.txt', '.wav']:
                        files_in_folder.append(file_path)
                
                if files_in_folder:
                    if course_name not in organized_files:
                        organized_files[course_name] = []
                    organized_files[course_name].extend(files_in_folder)
                    logger.info(f"课程 {course_name} 找到 {len(files_in_folder)} 个文件")
        
        return organized_files
    
    def organize_lectures(self) -> bool:
        """主要的整理流程"""
        logger.info("开始整理课堂笔记...")
        
        # 确保目标目录存在
        self.target_path.mkdir(parents=True, exist_ok=True)
        
        # 扫描并分组文件
        organized_files = self.scan_and_organize()
        
        if not organized_files:
            logger.info("没有找到需要整理的文件")
            return True
        
        # 移动文件
        success_count = 0
        for course_name, files in organized_files.items():
            logger.info(f"正在整理课程: {course_name}")
            if self.move_files(files, course_name):
                success_count += 1
                logger.info(f"课程 {course_name} 整理完成")
            else:
                logger.error(f"课程 {course_name} 整理失败")
        
        # 清理源目录
        for item in self.source_path.iterdir():
            if item.is_dir() and "录音" in item.name:
                self.clean_source_directory(item)
        
        logger.info(f"整理完成! 成功处理 {success_count}/{len(organized_files)} 个课程")
        return success_count == len(organized_files)
    
    # 为AI总结功能预留的接口
    def generate_course_summary(self, course_name: str) -> str:
        """
        生成课程总结 (预留接口)
        未来将使用大模型对txt文件进行总结
        """
        logger.info(f"生成课程总结: {course_name} (功能待实现)")
        return f"课程 {course_name} 的总结功能正在开发中..."
    
    def process_all_course_summaries(self) -> Dict[str, str]:
        """
        处理所有课程的总结 (预留接口)
        """
        summaries = {}
        for course_name in self.course_schedule.keys():
            summaries[course_name] = self.generate_course_summary(course_name)
        return summaries


def main():
    """主程序入口"""
    organizer = LectureOrganizer()
    
    try:
        success = organizer.organize_lectures()
        if success:
            print("✅ 课堂笔记整理完成!")
        else:
            print("❌ 课堂笔记整理过程中出现错误，请查看日志")
    except Exception as e:
        logger.error(f"程序执行失败: {e}")
        print(f"❌ 程序执行失败: {e}")


if __name__ == "__main__":
    main()

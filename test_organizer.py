#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本
用于测试课堂笔记整理工具的功能
"""

import os
import tempfile
from pathlib import Path
from datetime import datetime
import logging

from main import LectureOrganizer
from config import Config
from utils import parse_datetime_from_filename, get_weekday_chinese

# 配置测试日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_test_files():
    """创建测试文件"""
    # 创建临时测试目录
    test_dir = Path(tempfile.mkdtemp(prefix="lecture_test_"))
    logger.info(f"创建测试目录: {test_dir}")
    
    # 创建测试录音文件夹
    test_folders = [
        "2025_01_09_10_30_内录_会议模式_录音_1",  # 周四 10:30 - 应该匹配 DASE7503
        "2025_01_09_15_30_内录_会议模式_录音_2",  # 周四 15:30 - 应该匹配 DASE7507
        "2025_01_09_19_30_内录_会议模式_录音_3",  # 周四 19:30 - 应该匹配 DASE7501
        "2025_01_10_15_30_内录_会议模式_录音_4",  # 周五 15:30 - 应该匹配 DASE7137
        "2025_01_10_19_30_内录_会议模式_录音_5",  # 周五 19:30 - 应该匹配 CIVL7023
    ]
    
    for folder_name in test_folders:
        folder_path = test_dir / folder_name
        folder_path.mkdir(parents=True)
        
        # 创建测试文件
        txt_file = folder_path / f"{folder_name}.txt"
        wav_file = folder_path / f"{folder_name}.wav"
        
        txt_file.write_text(f"这是 {folder_name} 的测试文本内容")
        wav_file.write_text("这是模拟的音频文件内容")
        
        logger.info(f"创建测试文件夹: {folder_name}")
    
    return test_dir


def test_datetime_parsing():
    """测试日期时间解析功能"""
    logger.info("测试日期时间解析功能...")
    
    test_cases = [
        "2025_01_09_10_30_内录_会议模式_录音_1",
        "2025_09_04_11_23_内录_会议模式_录音",
        "invalid_filename",
        "2025_13_45_25_70_内录_会议模式_录音",  # 无效日期
    ]
    
    for filename in test_cases:
        dt = parse_datetime_from_filename(filename)
        if dt:
            weekday = get_weekday_chinese(dt)
            logger.info(f"✅ {filename} -> {dt} ({weekday})")
        else:
            logger.info(f"❌ {filename} -> 解析失败")


def test_course_matching():
    """测试课程匹配功能"""
    logger.info("测试课程匹配功能...")
    
    organizer = LectureOrganizer()
    
    test_times = [
        ("2025-01-09 10:30", "DASE7503 Robotic system integration"),
        ("2025-01-09 15:30", "DASE7507-1A Frontiers in robotics and intelligent systems"),
        ("2025-01-09 19:30", "DASE7501-1A Robot modelling, planning and control"),
        ("2025-01-10 15:30", "DASE7137-1A Virtual reality and applications"),
        ("2025-01-10 19:30", "CIVL7023 Industrialized construction with automation and robotics"),
        ("2025-01-09 12:00", None),  # 不在课程时间内
    ]
    
    for time_str, expected_course in test_times:
        dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M")
        matched_course = organizer.match_course_by_time(dt)
        
        if matched_course == expected_course:
            logger.info(f"✅ {time_str} -> {matched_course}")
        else:
            logger.error(f"❌ {time_str} -> 期望: {expected_course}, 实际: {matched_course}")


def test_directory_creation():
    """测试目录创建功能"""
    logger.info("测试目录创建功能...")
    
    organizer = LectureOrganizer()
    test_course = "DASE7503 Robotic system integration"
    
    # 使用临时目录进行测试
    original_target = organizer.target_path
    organizer.target_path = Path(tempfile.mkdtemp(prefix="lecture_test_target_"))
    
    try:
        course_dir = organizer.create_course_directory(test_course)
        
        # 检查目录结构
        expected_dirs = [
            course_dir,
            course_dir / "raw_data",
            course_dir / "raw_data" / "txt",
            course_dir / "raw_data" / "wav",
        ]
        
        all_exist = all(d.exists() for d in expected_dirs)
        summary_exists = (course_dir / "summary").exists()
        
        if all_exist and summary_exists:
            logger.info(f"✅ 目录结构创建成功: {test_course}")
        else:
            logger.error(f"❌ 目录结构创建失败: {test_course}")
            
    finally:
        # 清理测试目录
        import shutil
        shutil.rmtree(organizer.target_path)
        organizer.target_path = original_target


def run_integration_test():
    """运行集成测试"""
    logger.info("开始集成测试...")
    
    # 创建测试文件
    test_source = create_test_files()
    
    try:
        # 修改配置使用测试目录
        original_source = Config.SOURCE_PATH
        Config.SOURCE_PATH = test_source
        
        # 创建临时目标目录
        test_target = Path(tempfile.mkdtemp(prefix="lecture_test_target_"))
        original_target = Config.TARGET_PATH
        Config.TARGET_PATH = test_target
        
        # 运行整理器
        organizer = LectureOrganizer()
        organizer.source_path = test_source
        organizer.target_path = test_target
        
        success = organizer.organize_lectures()
        
        if success:
            logger.info("✅ 集成测试成功!")
            
            # 检查结果
            for course_name in organizer.course_schedule.keys():
                course_dir = test_target / course_name
                if course_dir.exists():
                    txt_files = list((course_dir / "raw_data" / "txt").glob("*.txt"))
                    wav_files = list((course_dir / "raw_data" / "wav").glob("*.wav"))
                    logger.info(f"课程 {course_name}: {len(txt_files)} 个txt文件, {len(wav_files)} 个wav文件")
        else:
            logger.error("❌ 集成测试失败!")
            
    finally:
        # 恢复原始配置
        Config.SOURCE_PATH = original_source
        Config.TARGET_PATH = original_target
        
        # 清理测试目录
        import shutil
        shutil.rmtree(test_source)
        shutil.rmtree(test_target)


def main():
    """运行所有测试"""
    logger.info("开始运行测试...")
    
    try:
        test_datetime_parsing()
        print()
        
        test_course_matching()
        print()
        
        test_directory_creation()
        print()
        
        run_integration_test()
        
        logger.info("所有测试完成!")
        
    except Exception as e:
        logger.error(f"测试过程中出现错误: {e}")


if __name__ == "__main__":
    main()

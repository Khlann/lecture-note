#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工具函数模块
包含各种辅助功能
"""

import os
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


def parse_datetime_from_filename(filename: str) -> Optional[datetime]:
    """
    从文件名中解析日期时间
    支持格式: 2025_09_04_10_25_内录_会议模式_录音_1
    """
    pattern = r'(\d{4})_(\d{2})_(\d{2})_(\d{2})_(\d{2})'
    match = re.search(pattern, filename)
    
    if match:
        try:
            year, month, day, hour, minute = map(int, match.groups())
            return datetime(year, month, day, hour, minute)
        except ValueError as e:
            logger.error(f"日期时间解析错误: {filename}, {e}")
    
    return None


def get_weekday_chinese(dt: datetime) -> str:
    """获取中文星期"""
    weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    return weekdays[dt.weekday()]


def safe_move_file(source: Path, target: Path) -> bool:
    """
    安全移动文件，如果目标文件存在则重命名
    """
    try:
        if target.exists():
            # 生成唯一文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            stem = target.stem
            suffix = target.suffix
            target = target.parent / f"{stem}_{timestamp}{suffix}"
        
        shutil.move(str(source), str(target))
        logger.info(f"文件移动成功: {source.name} -> {target.name}")
        return True
        
    except Exception as e:
        logger.error(f"文件移动失败: {source} -> {target}, 错误: {e}")
        return False


def safe_remove_directory(directory: Path) -> bool:
    """
    安全删除目录
    """
    try:
        if directory.exists() and directory.is_dir():
            shutil.rmtree(directory)
            logger.info(f"目录删除成功: {directory}")
            return True
    except Exception as e:
        logger.error(f"目录删除失败: {directory}, 错误: {e}")
    
    return False


def find_recording_folders(source_path: Path) -> List[Path]:
    """
    查找所有录音文件夹
    """
    recording_folders = []
    
    if not source_path.exists():
        logger.error(f"源路径不存在: {source_path}")
        return recording_folders
    
    for item in source_path.iterdir():
        if item.is_dir() and "录音" in item.name:
            recording_folders.append(item)
    
    logger.info(f"找到 {len(recording_folders)} 个录音文件夹")
    return recording_folders


def get_files_by_extension(directory: Path, extensions: List[str]) -> List[Path]:
    """
    获取指定扩展名的文件列表
    """
    files = []
    
    if not directory.exists():
        return files
    
    for file_path in directory.iterdir():
        if file_path.is_file() and file_path.suffix.lower() in extensions:
            files.append(file_path)
    
    return files


def create_directory_structure(base_path: Path, structure: dict) -> bool:
    """
    创建目录结构
    """
    try:
        for name, content in structure.items():
            if isinstance(content, dict):
                # 子目录
                sub_path = base_path / name
                sub_path.mkdir(parents=True, exist_ok=True)
                create_directory_structure(sub_path, content)
            else:
                # 文件
                file_path = base_path / name
                if not file_path.exists():
                    file_path.touch()
        
        return True
        
    except Exception as e:
        logger.error(f"创建目录结构失败: {e}")
        return False


def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小
    """
    if size_bytes == 0:
        return "0B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f}{size_names[i]}"


def get_file_info(file_path: Path) -> dict:
    """
    获取文件信息
    """
    if not file_path.exists():
        return {}
    
    stat = file_path.stat()
    return {
        "name": file_path.name,
        "size": stat.st_size,
        "size_formatted": format_file_size(stat.st_size),
        "created": datetime.fromtimestamp(stat.st_ctime),
        "modified": datetime.fromtimestamp(stat.st_mtime),
        "extension": file_path.suffix.lower()
    }


def validate_audio_file(file_path: Path) -> bool:
    """
    验证音频文件是否有效
    """
    audio_extensions = ['.wav', '.mp3', '.m4a', '.aac']
    return file_path.suffix.lower() in audio_extensions and file_path.exists()


def validate_text_file(file_path: Path) -> bool:
    """
    验证文本文件是否有效
    """
    text_extensions = ['.txt', '.doc', '.docx', '.pdf']
    return file_path.suffix.lower() in text_extensions and file_path.exists()


def backup_file(file_path: Path, backup_dir: Path) -> bool:
    """
    备份文件
    """
    try:
        backup_dir.mkdir(parents=True, exist_ok=True)
        backup_path = backup_dir / file_path.name
        shutil.copy2(file_path, backup_path)
        logger.info(f"文件备份成功: {file_path.name}")
        return True
    except Exception as e:
        logger.error(f"文件备份失败: {e}")
        return False

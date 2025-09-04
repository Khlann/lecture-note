#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
处理状态管理器
用于实现断点续存功能
"""

import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Set
import logging

logger = logging.getLogger(__name__)


class ProcessingManager:
    """处理状态管理器"""
    
    def __init__(self, status_dir: Path = Path("processing_status")):
        """
        初始化处理管理器
        
        Args:
            status_dir: 状态文件存储目录
        """
        self.status_dir = Path(status_dir)
        self.status_dir.mkdir(exist_ok=True)
        self.status_file = self.status_dir / "processing_status.json"
        self.status_data = self._load_status()
    
    def _load_status(self) -> Dict:
        """加载处理状态"""
        if self.status_file.exists():
            try:
                with open(self.status_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载状态文件失败: {e}")
        
        return {
            "sessions": {},  # 按课程和日期存储处理状态
            "failed_tasks": [],  # 失败的任务列表
            "completed_tasks": [],  # 已完成的任务列表
            "last_update": time.strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def _save_status(self):
        """保存处理状态"""
        try:
            self.status_data["last_update"] = time.strftime("%Y-%m-%d %H:%M:%S")
            with open(self.status_file, 'w', encoding='utf-8') as f:
                json.dump(self.status_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存状态文件失败: {e}")
    
    def get_session_key(self, course_name: str, session_date: str) -> str:
        """获取会话键"""
        return f"{course_name}_{session_date}"
    
    def start_processing(self, course_name: str, session_date: str, 
                        txt_files: List[Path]) -> bool:
        """
        开始处理会话
        
        Args:
            course_name: 课程名称
            session_date: 课程日期
            txt_files: txt文件列表
            
        Returns:
            bool: 是否成功开始处理
        """
        session_key = self.get_session_key(course_name, session_date)
        
        # 检查是否已经在处理中
        if session_key in self.status_data["sessions"]:
            session_info = self.status_data["sessions"][session_key]
            if session_info["status"] == "processing":
                logger.warning(f"会话 {session_key} 正在处理中")
                return False
        
        # 创建新的处理会话
        session_info = {
            "course_name": course_name,
            "session_date": session_date,
            "status": "processing",
            "start_time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "txt_files": [str(f) for f in txt_files],
            "processed_files": [],
            "failed_files": [],
            "current_step": "start",
            "summary_generated": False,
            "translation_generated": False,
            "error_count": 0,
            "last_error": None
        }
        
        self.status_data["sessions"][session_key] = session_info
        self._save_status()
        
        logger.info(f"开始处理会话: {session_key}")
        return True
    
    def update_processing_step(self, course_name: str, session_date: str, 
                              step: str, **kwargs) -> bool:
        """
        更新处理步骤
        
        Args:
            course_name: 课程名称
            session_date: 课程日期
            step: 当前步骤
            **kwargs: 其他更新信息
            
        Returns:
            bool: 更新是否成功
        """
        session_key = self.get_session_key(course_name, session_date)
        
        if session_key not in self.status_data["sessions"]:
            logger.error(f"会话 {session_key} 不存在")
            return False
        
        session_info = self.status_data["sessions"][session_key]
        session_info["current_step"] = step
        session_info["last_update"] = time.strftime("%Y-%m-%d %H:%M:%S")
        
        # 更新其他信息
        for key, value in kwargs.items():
            session_info[key] = value
        
        self._save_status()
        logger.info(f"更新处理步骤: {session_key} -> {step}")
        return True
    
    def mark_file_processed(self, course_name: str, session_date: str, 
                           file_path: str) -> bool:
        """
        标记文件已处理
        
        Args:
            course_name: 课程名称
            session_date: 课程日期
            file_path: 文件路径
            
        Returns:
            bool: 标记是否成功
        """
        session_key = self.get_session_key(course_name, session_date)
        
        if session_key not in self.status_data["sessions"]:
            return False
        
        session_info = self.status_data["sessions"][session_key]
        if file_path not in session_info["processed_files"]:
            session_info["processed_files"].append(file_path)
            self._save_status()
        
        return True
    
    def mark_file_failed(self, course_name: str, session_date: str, 
                        file_path: str, error: str) -> bool:
        """
        标记文件处理失败
        
        Args:
            course_name: 课程名称
            session_date: 课程日期
            file_path: 文件路径
            error: 错误信息
            
        Returns:
            bool: 标记是否成功
        """
        session_key = self.get_session_key(course_name, session_date)
        
        if session_key not in self.status_data["sessions"]:
            return False
        
        session_info = self.status_data["sessions"][session_key]
        if file_path not in session_info["failed_files"]:
            session_info["failed_files"].append({
                "file_path": file_path,
                "error": error,
                "failed_at": time.strftime("%Y-%m-%d %H:%M:%S")
            })
            session_info["error_count"] += 1
            session_info["last_error"] = error
            self._save_status()
        
        return True
    
    def complete_processing(self, course_name: str, session_date: str, 
                           success: bool = True) -> bool:
        """
        完成处理会话
        
        Args:
            course_name: 课程名称
            session_date: 课程日期
            success: 是否成功完成
            
        Returns:
            bool: 完成是否成功
        """
        session_key = self.get_session_key(course_name, session_date)
        
        if session_key not in self.status_data["sessions"]:
            return False
        
        session_info = self.status_data["sessions"][session_key]
        session_info["status"] = "completed" if success else "failed"
        session_info["end_time"] = time.strftime("%Y-%m-%d %H:%M:%S")
        
        # 移动到相应的列表
        if success:
            self.status_data["completed_tasks"].append(session_key)
        else:
            self.status_data["failed_tasks"].append(session_key)
        
        self._save_status()
        logger.info(f"完成处理会话: {session_key} (成功: {success})")
        return True
    
    def get_processing_status(self, course_name: str, session_date: str) -> Optional[Dict]:
        """
        获取处理状态
        
        Args:
            course_name: 课程名称
            session_date: 课程日期
            
        Returns:
            Optional[Dict]: 处理状态信息
        """
        session_key = self.get_session_key(course_name, session_date)
        return self.status_data["sessions"].get(session_key)
    
    def get_failed_sessions(self) -> List[Dict]:
        """获取失败的处理会话"""
        failed_sessions = []
        for session_key in self.status_data["failed_tasks"]:
            if session_key in self.status_data["sessions"]:
                failed_sessions.append(self.status_data["sessions"][session_key])
        return failed_sessions
    
    def get_incomplete_sessions(self) -> List[Dict]:
        """获取未完成的处理会话"""
        incomplete_sessions = []
        for session_key, session_info in self.status_data["sessions"].items():
            if session_info["status"] == "processing":
                incomplete_sessions.append(session_info)
        return incomplete_sessions
    
    def can_resume_processing(self, course_name: str, session_date: str) -> bool:
        """
        检查是否可以恢复处理
        
        Args:
            course_name: 课程名称
            session_date: 课程日期
            
        Returns:
            bool: 是否可以恢复
        """
        session_key = self.get_session_key(course_name, session_date)
        session_info = self.status_data["sessions"].get(session_key)
        
        if not session_info:
            return False
        
        # 检查是否正在处理中
        if session_info["status"] == "processing":
            return True
        
        # 检查是否失败但可以重试
        if session_info["status"] == "failed" and session_info["error_count"] < 3:
            return True
        
        return False
    
    def reset_session(self, course_name: str, session_date: str) -> bool:
        """
        重置会话状态
        
        Args:
            course_name: 课程名称
            session_date: 课程日期
            
        Returns:
            bool: 重置是否成功
        """
        session_key = self.get_session_key(course_name, session_date)
        
        if session_key in self.status_data["sessions"]:
            del self.status_data["sessions"][session_key]
        
        # 从失败列表中移除
        if session_key in self.status_data["failed_tasks"]:
            self.status_data["failed_tasks"].remove(session_key)
        
        self._save_status()
        logger.info(f"重置会话: {session_key}")
        return True
    
    def cleanup_old_sessions(self, days: int = 7) -> int:
        """
        清理旧的会话记录
        
        Args:
            days: 保留天数
            
        Returns:
            int: 清理的会话数量
        """
        current_time = time.time()
        cutoff_time = current_time - (days * 24 * 60 * 60)
        cleaned_count = 0
        
        sessions_to_remove = []
        for session_key, session_info in self.status_data["sessions"].items():
            if session_info["status"] == "completed":
                try:
                    # 解析时间戳
                    end_time = time.mktime(time.strptime(
                        session_info.get("end_time", session_info.get("start_time", "")),
                        "%Y-%m-%d %H:%M:%S"
                    ))
                    
                    if end_time < cutoff_time:
                        sessions_to_remove.append(session_key)
                except:
                    # 如果时间解析失败，保留记录
                    pass
        
        for session_key in sessions_to_remove:
            del self.status_data["sessions"][session_key]
            if session_key in self.status_data["completed_tasks"]:
                self.status_data["completed_tasks"].remove(session_key)
            cleaned_count += 1
        
        if cleaned_count > 0:
            self._save_status()
            logger.info(f"清理了 {cleaned_count} 个旧会话记录")
        
        return cleaned_count
    
    def get_status_summary(self) -> Dict:
        """获取状态摘要"""
        total_sessions = len(self.status_data["sessions"])
        completed_sessions = len(self.status_data["completed_tasks"])
        failed_sessions = len(self.status_data["failed_tasks"])
        processing_sessions = len(self.get_incomplete_sessions())
        
        return {
            "total_sessions": total_sessions,
            "completed_sessions": completed_sessions,
            "failed_sessions": failed_sessions,
            "processing_sessions": processing_sessions,
            "last_update": self.status_data["last_update"]
        }

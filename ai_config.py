#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI Agent配置管理
"""

import os
from pathlib import Path
from typing import Dict, Any
import json
import logging

logger = logging.getLogger(__name__)


class AIConfig:
    """AI配置管理类"""
    
    def __init__(self, config_file: str = "ai_config.json"):
        """
        初始化AI配置
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = Path(config_file)
        self.config = self._load_default_config()
        self.load_config()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """加载默认配置"""
        return {
            "api": {
                "base_url": "https://az.gptplus5.com/v1",
                "api_key": "",  # 需要用户设置
                "model": "gpt-4o",
                "max_tokens": 4000,
                "temperature": 0.3
            },
            "text_processing": {
                "chunk_size": 8000,
                "chunk_overlap": 200,
                "encoding": "utf-8"
            },
            "output": {
                "summary_format": "markdown",
                "translation_format": "markdown",
                "save_combined_text": True
            },
            "prompts": {
                "summary": """你是一位专业的学术助手，专门负责总结课堂笔记。请根据提供的课堂录音转录文本，生成一份结构化的课程总结。

要求：
1. 总结应该包含以下部分：
   - 课程主题和核心概念
   - 主要知识点（按逻辑顺序排列）
   - 重要公式、定理或定义
   - 实例和应用案例
   - 课堂讨论的重点问题
   - 作业或考试要点

2. 总结应该：
   - 使用清晰的中文表达
   - 保持学术严谨性
   - 突出重点内容
   - 结构清晰，便于复习

3. 如果文本包含多个部分，请整合所有相关内容

请基于以下课堂录音转录文本生成总结：""",
                
                "translate": """你是一位专业的翻译助手，专门负责将学术内容从英文翻译为中文。

要求：
1. 翻译应该：
   - 保持学术严谨性和准确性
   - 使用专业术语的标准中文表达
   - 保持原文的逻辑结构和段落组织
   - 确保翻译流畅自然

2. 对于专业术语：
   - 使用学术界认可的标准翻译
   - 首次出现时可在括号中保留英文原文
   - 保持术语翻译的一致性

3. 对于公式、代码或特殊格式：
   - 保持原格式不变
   - 只翻译说明性文字

请将以下英文内容翻译为中文："""
            }
        }
    
    def load_config(self) -> bool:
        """
        从文件加载配置
        
        Returns:
            bool: 加载是否成功
        """
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    self._merge_config(loaded_config)
                logger.info(f"配置已从文件加载: {self.config_file}")
                return True
            else:
                logger.info("配置文件不存在，使用默认配置")
                return False
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            return False
    
    def save_config(self) -> bool:
        """
        保存配置到文件
        
        Returns:
            bool: 保存是否成功
        """
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            logger.info(f"配置已保存到文件: {self.config_file}")
            return True
        except Exception as e:
            logger.error(f"保存配置文件失败: {e}")
            return False
    
    def _merge_config(self, loaded_config: Dict[str, Any]):
        """合并配置"""
        def merge_dict(base: dict, update: dict):
            for key, value in update.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    merge_dict(base[key], value)
                else:
                    base[key] = value
        
        merge_dict(self.config, loaded_config)
    
    def get(self, key_path: str, default=None):
        """
        获取配置值
        
        Args:
            key_path: 配置键路径，如 "api.api_key"
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key_path.split('.')
        value = self.config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path: str, value: Any):
        """
        设置配置值
        
        Args:
            key_path: 配置键路径
            value: 配置值
        """
        keys = key_path.split('.')
        config = self.config
        
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        
        config[keys[-1]] = value
        logger.info(f"配置已更新: {key_path} = {value}")
    
    def validate_config(self) -> Dict[str, str]:
        """
        验证配置
        
        Returns:
            Dict[str, str]: 验证结果，key为配置项，value为错误信息
        """
        errors = {}
        
        # 检查API配置
        api_key = self.get("api.api_key")
        if not api_key:
            errors["api.api_key"] = "API密钥不能为空"
        
        base_url = self.get("api.base_url")
        if not base_url:
            errors["api.base_url"] = "API基础URL不能为空"
        
        # 检查数值配置
        max_tokens = self.get("api.max_tokens")
        if not isinstance(max_tokens, int) or max_tokens <= 0:
            errors["api.max_tokens"] = "最大token数必须是正整数"
        
        chunk_size = self.get("text_processing.chunk_size")
        if not isinstance(chunk_size, int) or chunk_size <= 0:
            errors["text_processing.chunk_size"] = "分块大小必须是正整数"
        
        chunk_overlap = self.get("text_processing.chunk_overlap")
        if not isinstance(chunk_overlap, int) or chunk_overlap < 0:
            errors["text_processing.chunk_overlap"] = "分块重叠必须是非负整数"
        
        if chunk_size and chunk_overlap and chunk_overlap >= chunk_size:
            errors["text_processing.chunk_overlap"] = "分块重叠必须小于分块大小"
        
        return errors
    
    def setup_from_env(self):
        """从环境变量设置配置"""
        # 从环境变量读取API密钥
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.set("api.api_key", api_key)
            logger.info("已从环境变量设置API密钥")
        
        # 从环境变量读取其他配置
        base_url = os.getenv("OPENAI_BASE_URL")
        if base_url:
            self.set("api.base_url", base_url)
        
        model = os.getenv("OPENAI_MODEL")
        if model:
            self.set("api.model", model)
    
    def get_api_config(self) -> Dict[str, Any]:
        """获取API配置"""
        return {
            "base_url": self.get("api.base_url"),
            "api_key": self.get("api.api_key"),
            "model": self.get("api.model"),
            "max_tokens": self.get("api.max_tokens"),
            "temperature": self.get("api.temperature")
        }
    
    def get_text_processing_config(self) -> Dict[str, Any]:
        """获取文本处理配置"""
        return {
            "chunk_size": self.get("text_processing.chunk_size"),
            "chunk_overlap": self.get("text_processing.chunk_overlap"),
            "encoding": self.get("text_processing.encoding")
        }
    
    def get_prompts(self) -> Dict[str, str]:
        """获取prompt配置"""
        return self.get("prompts", {})
    
    def update_prompt(self, prompt_type: str, prompt: str) -> bool:
        """
        更新prompt
        
        Args:
            prompt_type: prompt类型
            prompt: prompt内容
            
        Returns:
            bool: 更新是否成功
        """
        if prompt_type in ["summary", "translate"]:
            self.set(f"prompts.{prompt_type}", prompt)
            return True
        else:
            logger.error(f"未知的prompt类型: {prompt_type}")
            return False
    
    def reset_to_default(self):
        """重置为默认配置"""
        self.config = self._load_default_config()
        logger.info("配置已重置为默认值")
    
    def export_config(self, export_file: str) -> bool:
        """
        导出配置到指定文件
        
        Args:
            export_file: 导出文件路径
            
        Returns:
            bool: 导出是否成功
        """
        try:
            with open(export_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            logger.info(f"配置已导出到: {export_file}")
            return True
        except Exception as e:
            logger.error(f"导出配置失败: {e}")
            return False
    
    def import_config(self, import_file: str) -> bool:
        """
        从指定文件导入配置
        
        Args:
            import_file: 导入文件路径
            
        Returns:
            bool: 导入是否成功
        """
        try:
            with open(import_file, 'r', encoding='utf-8') as f:
                imported_config = json.load(f)
                self._merge_config(imported_config)
            logger.info(f"配置已从文件导入: {import_file}")
            return True
        except Exception as e:
            logger.error(f"导入配置失败: {e}")
            return False


def create_default_config_file():
    """创建默认配置文件"""
    config = AIConfig()
    config.save_config()
    print(f"默认配置文件已创建: {config.config_file}")
    print("请编辑配置文件设置您的API密钥和其他参数")


if __name__ == "__main__":
    # 创建默认配置文件
    create_default_config_file()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI Agent模块
用于处理课程总结和翻译功能
"""

import os
import re
import json
import time
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)


class LectureAIAgent:
    """课堂笔记AI处理代理"""
    
    def __init__(self, api_key: str, base_url: str = "https://az.gptplus5.com/v1"):
        """
        初始化AI代理
        
        Args:
            api_key: OpenAI API密钥
            base_url: API基础URL
        """
        self.client = OpenAI(
            base_url=base_url,
            api_key=api_key
        )
        self.model = "gpt-4o"
        self.max_tokens = 4000  # 可根据需要调整
        
        # 文本分块配置
        self.chunk_size = 8000  # 每个分块的最大字符数
        self.chunk_overlap = 200  # 分块之间的重叠字符数
        
        # 加载prompt模板
        self.prompts = self._load_prompts()
    
    def _load_prompts(self) -> Dict[str, str]:
        """加载prompt模板"""
        return {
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
    
    def update_prompt(self, prompt_type: str, new_prompt: str) -> bool:
        """
        更新prompt模板
        
        Args:
            prompt_type: prompt类型 ('summary' 或 'translate')
            new_prompt: 新的prompt内容
            
        Returns:
            bool: 更新是否成功
        """
        if prompt_type in self.prompts:
            self.prompts[prompt_type] = new_prompt
            logger.info(f"已更新 {prompt_type} prompt")
            return True
        else:
            logger.error(f"未知的prompt类型: {prompt_type}")
            return False
    
    def split_text(self, text: str) -> List[str]:
        """
        将长文本分割为多个块，便于处理
        
        Args:
            text: 要分割的文本
            
        Returns:
            List[str]: 分割后的文本块列表
        """
        if len(text) <= self.chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.chunk_size
            
            # 如果不是最后一块，尝试在句号或换行处分割
            if end < len(text):
                # 寻找最近的句号或换行符
                for i in range(end, max(start + self.chunk_size - 500, start), -1):
                    if text[i] in ['。', '\n', '.']:
                        end = i + 1
                        break
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # 下一个块的开始位置，考虑重叠
            start = end - self.chunk_overlap
            if start >= len(text):
                break
        
        logger.info(f"文本已分割为 {len(chunks)} 个块")
        return chunks
    
    def _call_openai(self, messages: List[Dict[str, str]], max_retries: int = 3) -> Optional[str]:
        """
        调用OpenAI API
        
        Args:
            messages: 消息列表
            max_retries: 最大重试次数
            
        Returns:
            Optional[str]: API响应内容，失败时返回None
        """
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=self.max_tokens,
                    temperature=0.3  # 降低随机性，提高一致性
                )
                
                content = response.choices[0].message.content
                logger.info(f"API调用成功，返回内容长度: {len(content)}")
                return content
                
            except Exception as e:
                logger.warning(f"API调用失败 (尝试 {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # 指数退避
                else:
                    logger.error(f"API调用最终失败: {e}")
                    return None
    
    def generate_summary(self, text: str) -> Optional[str]:
        """
        生成课程总结
        
        Args:
            text: 课程转录文本
            
        Returns:
            Optional[str]: 生成的总结，失败时返回None
        """
        logger.info("开始生成课程总结...")
        
        # 分割文本
        chunks = self.split_text(text)
        
        if len(chunks) == 1:
            # 单块处理
            messages = [
                {"role": "system", "content": self.prompts["summary"]},
                {"role": "user", "content": text}
            ]
            
            return self._call_openai(messages)
        
        else:
            # 多块处理
            summaries = []
            
            for i, chunk in enumerate(chunks):
                logger.info(f"处理第 {i + 1}/{len(chunks)} 个文本块...")
                
                messages = [
                    {"role": "system", "content": self.prompts["summary"]},
                    {"role": "user", "content": f"这是第{i+1}部分内容：\n\n{chunk}"}
                ]
                
                chunk_summary = self._call_openai(messages)
                if chunk_summary:
                    summaries.append(f"## 第{i+1}部分总结\n{chunk_summary}")
                else:
                    logger.error(f"第{i+1}个文本块处理失败")
            
            if summaries:
                # 合并所有部分的总结
                combined_summary = "\n\n".join(summaries)
                
                # 生成最终整合总结
                final_messages = [
                    {"role": "system", "content": "请将以下多个部分的课程总结整合为一份完整的、结构化的课程总结。"},
                    {"role": "user", "content": combined_summary}
                ]
                
                final_summary = self._call_openai(final_messages)
                return final_summary if final_summary else combined_summary
            
            return None
    
    def translate_text(self, text: str) -> Optional[str]:
        """
        翻译文本为中文
        
        Args:
            text: 要翻译的英文文本
            
        Returns:
            Optional[str]: 翻译后的中文文本，失败时返回None
        """
        logger.info("开始翻译文本...")
        
        # 分割文本
        chunks = self.split_text(text)
        
        if len(chunks) == 1:
            # 单块处理
            messages = [
                {"role": "system", "content": self.prompts["translate"]},
                {"role": "user", "content": text}
            ]
            
            return self._call_openai(messages)
        
        else:
            # 多块处理
            translations = []
            
            for i, chunk in enumerate(chunks):
                logger.info(f"翻译第 {i + 1}/{len(chunks)} 个文本块...")
                
                messages = [
                    {"role": "system", "content": self.prompts["translate"]},
                    {"role": "user", "content": chunk}
                ]
                
                chunk_translation = self._call_openai(messages)
                if chunk_translation:
                    translations.append(chunk_translation)
                else:
                    logger.error(f"第{i+1}个文本块翻译失败")
            
            if translations:
                return "\n\n".join(translations)
            
            return None
    
    def process_course_files(self, course_name: str, txt_files: List[Path], 
                           session_date: str = None) -> Dict[str, str]:
        """
        处理课程的所有txt文件
        
        Args:
            course_name: 课程名称
            txt_files: txt文件路径列表
            session_date: 课程日期，用于文件命名
            
        Returns:
            Dict[str, str]: 处理结果，包含summary和translation
        """
        logger.info(f"开始处理课程: {course_name}")
        
        # 读取并合并所有txt文件
        combined_text = ""
        file_info = []
        
        for txt_file in txt_files:
            try:
                with open(txt_file, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        combined_text += f"\n\n--- {txt_file.name} ---\n\n{content}"
                        file_info.append({
                            'name': txt_file.name,
                            'size': len(content),
                            'path': str(txt_file)
                        })
            except Exception as e:
                logger.error(f"读取文件失败 {txt_file}: {e}")
        
        if not combined_text.strip():
            logger.warning(f"课程 {course_name} 没有有效的文本内容")
            return {"summary": "", "translation": "", "file_info": file_info}
        
        logger.info(f"合并文本长度: {len(combined_text)} 字符，包含 {len(file_info)} 个文件")
        
        # 生成总结
        summary = self.generate_summary(combined_text)
        if not summary:
            logger.error(f"课程 {course_name} 总结生成失败")
            summary = "总结生成失败，请检查文本内容或API配置"
        
        # 生成翻译
        translation = self.translate_text(combined_text)
        if not translation:
            logger.error(f"课程 {course_name} 翻译生成失败")
            translation = "翻译生成失败，请检查文本内容或API配置"
        
        return {
            "summary": summary,
            "translation": translation,
            "file_info": file_info,
            "session_date": session_date,
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def save_results(self, course_name: str, results: Dict[str, str], output_dir: Path) -> bool:
        """
        保存处理结果到文件
        
        Args:
            course_name: 课程名称
            results: 处理结果
            output_dir: 输出目录
            
        Returns:
            bool: 保存是否成功
        """
        try:
            # 创建输出目录
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 生成文件名（按时间区分）
            session_date = results.get("session_date", "")
            if session_date:
                # 使用课程日期作为文件名的一部分
                date_suffix = session_date.replace("-", "_")
                summary_filename = f"{course_name}_{date_suffix}_summary.md"
                translation_filename = f"{course_name}_{date_suffix}_translation.md"
            else:
                # 使用当前时间作为文件名的一部分
                current_time = time.strftime("%Y%m%d_%H%M%S")
                summary_filename = f"{course_name}_{current_time}_summary.md"
                translation_filename = f"{course_name}_{current_time}_translation.md"
            
            # 保存总结
            if results.get("summary"):
                summary_file = output_dir / summary_filename
                with open(summary_file, 'w', encoding='utf-8') as f:
                    f.write(f"# {course_name} - 课程总结\n\n")
                    if session_date:
                        f.write(f"**课程日期**: {session_date}\n\n")
                    f.write(f"**处理时间**: {results.get('processed_at', '')}\n\n")
                    f.write(f"**包含文件**: {len(results.get('file_info', []))} 个\n\n")
                    f.write("---\n\n")
                    f.write(results["summary"])
                logger.info(f"总结已保存: {summary_file}")
            
            # 保存翻译
            if results.get("translation"):
                translation_file = output_dir / translation_filename
                with open(translation_file, 'w', encoding='utf-8') as f:
                    f.write(f"# {course_name} - 中文翻译\n\n")
                    if session_date:
                        f.write(f"**课程日期**: {session_date}\n\n")
                    f.write(f"**处理时间**: {results.get('processed_at', '')}\n\n")
                    f.write(f"**包含文件**: {len(results.get('file_info', []))} 个\n\n")
                    f.write("---\n\n")
                    f.write(results["translation"])
                logger.info(f"翻译已保存: {translation_file}")
            
            # 保存处理状态文件
            status_file = output_dir / f"{course_name}_processing_status.json"
            status_data = {
                "course_name": course_name,
                "session_date": session_date,
                "processed_at": results.get("processed_at", ""),
                "file_count": len(results.get("file_info", [])),
                "summary_file": summary_filename if results.get("summary") else None,
                "translation_file": translation_filename if results.get("translation") else None,
                "file_info": results.get("file_info", []),
                "status": "completed"
            }
            
            with open(status_file, 'w', encoding='utf-8') as f:
                json.dump(status_data, f, ensure_ascii=False, indent=2)
            
            return True
            
        except Exception as e:
            logger.error(f"保存结果失败: {e}")
            return False
    
    def update_model_config(self, model: str = None, max_tokens: int = None, 
                          chunk_size: int = None, chunk_overlap: int = None):
        """
        更新模型配置
        
        Args:
            model: 模型名称
            max_tokens: 最大token数
            chunk_size: 分块大小
            chunk_overlap: 分块重叠
        """
        if model:
            self.model = model
        if max_tokens:
            self.max_tokens = max_tokens
        if chunk_size:
            self.chunk_size = chunk_size
        if chunk_overlap:
            self.chunk_overlap = chunk_overlap
        
        logger.info(f"模型配置已更新: model={self.model}, max_tokens={self.max_tokens}, "
                   f"chunk_size={self.chunk_size}, chunk_overlap={self.chunk_overlap}")

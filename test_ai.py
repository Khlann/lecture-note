#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI功能测试脚本
"""

import os
import tempfile
from pathlib import Path
import logging

# 配置测试日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from ai_agent import LectureAIAgent
from ai_config import AIConfig


def create_test_config():
    """创建测试配置"""
    config = AIConfig("test_ai_config.json")
    
    # 设置测试API密钥（需要用户提供真实密钥）
    test_api_key = input("请输入测试用的API密钥: ").strip()
    if not test_api_key:
        print("❌ 需要API密钥才能进行测试")
        return None
    
    config.set("api.api_key", test_api_key)
    config.set("api.base_url", "https://az.gptplus5.com/v1")
    config.set("api.model", "gpt-4o")
    config.set("api.max_tokens", 1000)  # 测试时使用较小的token数
    config.set("text_processing.chunk_size", 2000)  # 测试时使用较小的分块
    config.set("text_processing.chunk_overlap", 100)
    
    config.save_config()
    return config


def create_test_files():
    """创建测试文件"""
    # 创建临时测试目录
    test_dir = Path(tempfile.mkdtemp(prefix="ai_test_"))
    logger.info(f"创建测试目录: {test_dir}")
    
    # 创建测试课程目录
    course_dir = test_dir / "DASE7503 Robotic system integration"
    txt_dir = course_dir / "raw_data" / "txt"
    txt_dir.mkdir(parents=True)
    
    # 创建测试txt文件
    test_content1 = """
Lecture 1: Introduction to Robotic Systems

Today we discussed the fundamental concepts of robotic systems. A robot is a machine that can perform tasks automatically or with minimal human intervention. The key components of a robotic system include:

1. Sensors - to perceive the environment
2. Actuators - to interact with the environment  
3. Control system - to coordinate sensor inputs and actuator outputs
4. Power system - to provide energy

We also covered the different types of robots:
- Industrial robots for manufacturing
- Service robots for domestic and commercial use
- Mobile robots for exploration and transportation
- Humanoid robots that mimic human appearance and behavior

The lecture emphasized the importance of safety in robotic systems and the need for proper programming and control algorithms.
"""
    
    test_content2 = """
Lecture 2: Robot Kinematics and Dynamics

In this lecture, we delved deeper into the mathematical foundations of robotics. Robot kinematics deals with the study of motion without considering the forces that cause it.

Forward kinematics: Given the joint angles, determine the position and orientation of the end-effector.
Inverse kinematics: Given the desired position and orientation of the end-effector, determine the required joint angles.

We learned about:
- Coordinate frames and transformations
- Denavit-Hartenberg parameters
- Jacobian matrices
- Workspace analysis

The dynamics equations were also introduced, showing how forces and torques relate to motion through Newton's laws and Euler's equations.
"""
    
    # 写入测试文件
    (txt_dir / "lecture1.txt").write_text(test_content1.strip())
    (txt_dir / "lecture2.txt").write_text(test_content2.strip())
    
    logger.info(f"创建测试文件: {len(list(txt_dir.glob('*.txt')))} 个txt文件")
    return test_dir, course_dir


def test_ai_agent():
    """测试AI代理"""
    print("🧪 开始AI功能测试...")
    
    # 创建测试配置
    config = create_test_config()
    if not config:
        return False
    
    # 创建AI代理
    api_config = config.get_api_config()
    ai_agent = LectureAIAgent(
        api_key=api_config["api_key"],
        base_url=api_config["base_url"]
    )
    ai_agent.model = api_config["model"]
    ai_agent.max_tokens = api_config["max_tokens"]
    
    # 更新文本处理配置
    text_config = config.get_text_processing_config()
    ai_agent.chunk_size = text_config["chunk_size"]
    ai_agent.chunk_overlap = text_config["chunk_overlap"]
    
    # 创建测试文件
    test_dir, course_dir = create_test_files()
    
    try:
        # 获取测试文件
        txt_dir = course_dir / "raw_data" / "txt"
        txt_files = list(txt_dir.glob("*.txt"))
        
        print(f"📁 找到 {len(txt_files)} 个测试文件")
        
        # 测试文本拼接
        print("\n📝 测试文本拼接...")
        combined_text = ""
        for txt_file in txt_files:
            content = txt_file.read_text(encoding='utf-8').strip()
            combined_text += f"\n\n--- {txt_file.name} ---\n\n{content}"
        
        print(f"✅ 文本拼接完成，总长度: {len(combined_text)} 字符")
        
        # 测试文本分块
        print("\n✂️ 测试文本分块...")
        chunks = ai_agent.split_text(combined_text)
        print(f"✅ 文本分块完成，共 {len(chunks)} 个块")
        
        # 测试翻译功能
        print("\n🌐 测试翻译功能...")
        test_text = "This is a test message for translation functionality."
        translation = ai_agent.translate_text(test_text)
        
        if translation:
            print("✅ 翻译功能正常")
            print(f"原文: {test_text}")
            print(f"译文: {translation}")
        else:
            print("❌ 翻译功能失败")
            return False
        
        # 测试总结功能
        print("\n📋 测试总结功能...")
        summary = ai_agent.generate_summary(combined_text)
        
        if summary:
            print("✅ 总结功能正常")
            print(f"总结长度: {len(summary)} 字符")
            print(f"总结预览: {summary[:200]}...")
        else:
            print("❌ 总结功能失败")
            return False
        
        # 测试完整处理流程
        print("\n🔄 测试完整处理流程...")
        results = ai_agent.process_course_files("DASE7503 Robotic system integration", txt_files)
        
        if results.get("summary") and results.get("translation"):
            print("✅ 完整处理流程正常")
            
            # 测试保存结果
            success = ai_agent.save_results("DASE7503 Robotic system integration", results, course_dir)
            if success:
                print("✅ 结果保存功能正常")
                
                # 检查生成的文件
                summary_file = course_dir / "DASE7503 Robotic system integration_summary.md"
                translation_file = course_dir / "DASE7503 Robotic system integration_translation.md"
                
                if summary_file.exists() and translation_file.exists():
                    print("✅ 文件生成正常")
                    print(f"总结文件大小: {summary_file.stat().st_size} 字节")
                    print(f"翻译文件大小: {translation_file.stat().st_size} 字节")
                else:
                    print("❌ 文件生成失败")
                    return False
            else:
                print("❌ 结果保存失败")
                return False
        else:
            print("❌ 完整处理流程失败")
            return False
        
        print("\n🎉 所有测试通过!")
        return True
        
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")
        logger.error(f"测试错误: {e}")
        return False
        
    finally:
        # 清理测试文件
        import shutil
        shutil.rmtree(test_dir)
        print("🧹 测试文件已清理")


def test_prompt_management():
    """测试Prompt管理"""
    print("\n📝 测试Prompt管理...")
    
    config = AIConfig("test_prompt_config.json")
    
    # 测试更新Prompt
    test_summary_prompt = "你是一个测试总结助手。"
    test_translate_prompt = "你是一个测试翻译助手。"
    
    config.update_prompt("summary", test_summary_prompt)
    config.update_prompt("translate", test_translate_prompt)
    
    # 验证Prompt更新
    if (config.get("prompts.summary") == test_summary_prompt and 
        config.get("prompts.translate") == test_translate_prompt):
        print("✅ Prompt管理功能正常")
        return True
    else:
        print("❌ Prompt管理功能失败")
        return False


def main():
    """主测试函数"""
    print("=" * 60)
    print("🤖 AI功能测试")
    print("=" * 60)
    
    try:
        # 测试Prompt管理
        if not test_prompt_management():
            print("❌ Prompt管理测试失败")
            return
        
        # 测试AI代理
        if not test_ai_agent():
            print("❌ AI代理测试失败")
            return
        
        print("\n🎉 所有测试完成!")
        
    except KeyboardInterrupt:
        print("\n\n👋 测试被用户中断")
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        logger.error(f"测试错误: {e}")


if __name__ == "__main__":
    main()

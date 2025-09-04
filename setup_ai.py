#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI功能快速设置脚本
帮助用户快速配置AI相关功能
"""

import os
import sys
from pathlib import Path
import json

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ai_config import AIConfig


def print_banner():
    """打印横幅"""
    print("=" * 60)
    print("🤖 AI功能快速设置")
    print("=" * 60)
    print("帮助您快速配置AI相关功能")
    print()


def setup_api_config():
    """设置API配置"""
    print("\n🔧 设置API配置...")
    
    config = AIConfig()
    
    # 获取API密钥
    print("请输入您的OpenAI API密钥:")
    print("(可以从 https://platform.openai.com/api-keys 获取)")
    api_key = input("API密钥: ").strip()
    
    if not api_key:
        print("❌ API密钥不能为空")
        return False
    
    # 设置API配置
    config.set("api.api_key", api_key)
    config.set("api.base_url", "https://az.gptplus5.com/v1")
    config.set("api.model", "gpt-4o")
    config.set("api.max_tokens", 4000)
    config.set("api.temperature", 0.3)
    
    # 设置文本处理配置
    config.set("text_processing.chunk_size", 8000)
    config.set("text_processing.chunk_overlap", 200)
    config.set("text_processing.encoding", "utf-8")
    
    # 保存配置
    if config.save_config():
        print("✅ API配置已保存")
        return True
    else:
        print("❌ API配置保存失败")
        return False


def test_connection():
    """测试连接"""
    print("\n🧪 测试API连接...")
    
    config = AIConfig()
    
    # 检查配置
    errors = config.validate_config()
    if errors:
        print("❌ 配置错误:")
        for key, error in errors.items():
            print(f"  - {key}: {error}")
        return False
    
    try:
        from ai_agent import LectureAIAgent
        
        api_config = config.get_api_config()
        ai_agent = LectureAIAgent(
            api_key=api_config["api_key"],
            base_url=api_config["base_url"]
        )
        
        # 测试简单请求
        test_text = "Hello, this is a test message."
        result = ai_agent.translate_text(test_text)
        
        if result:
            print("✅ API连接测试成功!")
            print(f"测试结果: {result}")
            return True
        else:
            print("❌ API连接测试失败")
            return False
            
    except Exception as e:
        print(f"❌ 连接测试失败: {e}")
        return False


def show_config():
    """显示当前配置"""
    print("\n📋 当前配置:")
    print("-" * 40)
    
    config = AIConfig()
    
    api_config = config.get_api_config()
    print(f"API基础URL: {api_config['base_url']}")
    print(f"模型: {api_config['model']}")
    print(f"最大Token: {api_config['max_tokens']}")
    print(f"API密钥: {'已设置' if api_config['api_key'] else '未设置'}")
    
    text_config = config.get_text_processing_config()
    print(f"分块大小: {text_config['chunk_size']}")
    print(f"分块重叠: {text_config['chunk_overlap']}")


def install_dependencies():
    """安装依赖"""
    print("\n📦 安装依赖包...")
    
    try:
        import subprocess
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ 依赖包安装成功")
            return True
        else:
            print(f"❌ 依赖包安装失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ 安装依赖时出错: {e}")
        return False


def main():
    """主函数"""
    print_banner()
    
    while True:
        print("\n请选择操作:")
        print("1. 安装依赖包")
        print("2. 设置API配置")
        print("3. 测试API连接")
        print("4. 查看当前配置")
        print("5. 退出")
        print("-" * 30)
        
        choice = input("请输入选项 (1-5): ").strip()
        
        if choice == '1':
            install_dependencies()
        elif choice == '2':
            setup_api_config()
        elif choice == '3':
            test_connection()
        elif choice == '4':
            show_config()
        elif choice == '5':
            print("\n👋 设置完成，再见!")
            break
        else:
            print("❌ 无效选项，请重新选择")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
课堂笔记整理工具 - 主入口
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.core.main import main as core_main
from src.ai.ai_processor import main as ai_main

def main():
    """主程序入口"""
    print("=" * 60)
    print("🎓 课堂笔记整理工具")
    print("=" * 60)
    print("请选择功能:")
    print("1. 基础文件整理")
    print("2. AI处理课程")
    print("3. 退出")
    print("-" * 40)
    
    while True:
        try:
            choice = input("请输入选项 (1-3): ").strip()
            
            if choice == '1':
                core_main()
                break
            elif choice == '2':
                ai_main()
                break
            elif choice == '3':
                print("\n👋 再见!")
                break
            else:
                print("❌ 无效选项，请重新选择")
                
        except KeyboardInterrupt:
            print("\n\n👋 程序被用户中断，再见!")
            break
        except Exception as e:
            print(f"❌ 发生错误: {e}")

if __name__ == "__main__":
    main()

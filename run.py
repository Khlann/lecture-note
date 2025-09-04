#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
课堂笔记整理工具启动脚本
提供交互式菜单和选项
"""

import sys
import os
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import LectureOrganizer
from config import Config
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def print_banner():
    """打印程序横幅"""
    print("=" * 60)
    print("🎓 课堂笔记整理工具")
    print("=" * 60)
    print("用于自动整理录音笔存储的课堂笔记文件")
    print()


def print_menu():
    """打印菜单"""
    print("\n请选择操作:")
    print("1. 整理课堂笔记")
    print("2. 检查配置")
    print("3. 运行测试")
    print("4. 查看课程时间表")
    print("5. AI处理课程")
    print("6. 退出")
    print("-" * 40)


def check_configuration():
    """检查配置"""
    print("\n🔍 检查配置...")
    
    # 检查源目录
    if Config.SOURCE_PATH.exists():
        print(f"✅ 源目录存在: {Config.SOURCE_PATH}")
        
        # 统计录音文件夹数量
        recording_folders = [f for f in Config.SOURCE_PATH.iterdir() 
                           if f.is_dir() and "录音" in f.name]
        print(f"📁 找到 {len(recording_folders)} 个录音文件夹")
        
        if recording_folders:
            print("录音文件夹列表:")
            for folder in recording_folders[:5]:  # 只显示前5个
                print(f"  - {folder.name}")
            if len(recording_folders) > 5:
                print(f"  ... 还有 {len(recording_folders) - 5} 个文件夹")
    else:
        print(f"❌ 源目录不存在: {Config.SOURCE_PATH}")
        return False
    
    # 检查目标目录
    if Config.validate_paths():
        print(f"✅ 目标目录准备就绪: {Config.TARGET_PATH}")
    else:
        print(f"❌ 目标目录配置错误")
        return False
    
    # 检查课程配置
    print(f"📚 配置了 {len(Config.COURSE_SCHEDULE)} 门课程")
    
    return True


def show_course_schedule():
    """显示课程时间表"""
    print("\n📚 课程时间表:")
    print("-" * 80)
    print(f"{'课程名称':<50} {'时间':<15} {'星期':<8}")
    print("-" * 80)
    
    for course_name, schedule in Config.COURSE_SCHEDULE.items():
        print(f"{course_name:<50} {schedule['time']:<15} {schedule['day']:<8}")
    
    print("-" * 80)


def run_tests():
    """运行测试"""
    print("\n🧪 运行测试...")
    
    try:
        import test_organizer
        test_organizer.main()
    except ImportError:
        print("❌ 无法导入测试模块")
    except Exception as e:
        print(f"❌ 测试运行失败: {e}")


def organize_lectures():
    """整理课堂笔记"""
    print("\n📚 开始整理课堂笔记...")
    
    # 先检查配置
    if not check_configuration():
        print("❌ 配置检查失败，请检查路径设置")
        return False
    
    # 确认操作
    print("\n⚠️  注意: 此操作将移动文件并清理源目录")
    confirm = input("确认继续? (y/N): ").strip().lower()
    
    if confirm not in ['y', 'yes']:
        print("❌ 操作已取消")
        return False
    
    # 运行整理器
    organizer = LectureOrganizer()
    
    try:
        success = organizer.organize_lectures()
        
        if success:
            print("✅ 课堂笔记整理完成!")
            
            # 显示结果统计
            print("\n📊 整理结果:")
            for course_name in Config.COURSE_SCHEDULE.keys():
                course_dir = Config.TARGET_PATH / course_name
                if course_dir.exists():
                    txt_count = len(list((course_dir / "raw_data" / "txt").glob("*.txt")))
                    wav_count = len(list((course_dir / "raw_data" / "wav").glob("*.wav")))
                    print(f"  {course_name}: {txt_count} 个txt文件, {wav_count} 个wav文件")
        else:
            print("❌ 整理过程中出现错误，请查看日志文件")
        
        return success
        
    except Exception as e:
        print(f"❌ 整理失败: {e}")
        logger.error(f"整理失败: {e}")
        return False


def launch_ai_processor():
    """启动AI处理器"""
    print("\n🤖 启动AI处理器...")
    
    try:
        import ai_processor
        ai_processor.main()
    except ImportError:
        print("❌ 无法导入AI处理器模块")
    except Exception as e:
        print(f"❌ AI处理器启动失败: {e}")


def main():
    """主程序"""
    print_banner()
    
    while True:
        print_menu()
        
        try:
            choice = input("请输入选项 (1-6): ").strip()
            
            if choice == '1':
                organize_lectures()
            elif choice == '2':
                check_configuration()
            elif choice == '3':
                run_tests()
            elif choice == '4':
                show_course_schedule()
            elif choice == '5':
                launch_ai_processor()
            elif choice == '6':
                print("\n👋 再见!")
                break
            else:
                print("❌ 无效选项，请重新选择")
                
        except KeyboardInterrupt:
            print("\n\n👋 程序被用户中断，再见!")
            break
        except Exception as e:
            print(f"❌ 发生错误: {e}")
            logger.error(f"程序错误: {e}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试新功能：按时间区分子文件和断点续存
"""

import os
import tempfile
from pathlib import Path
import logging

# 配置测试日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from processing_manager import ProcessingManager
from ai_agent import LectureAIAgent
from ai_config import AIConfig


def test_processing_manager():
    """测试处理状态管理器"""
    print("\n🧪 测试处理状态管理器...")
    
    # 创建临时状态目录
    temp_dir = Path(tempfile.mkdtemp(prefix="processing_test_"))
    manager = ProcessingManager(temp_dir)
    
    # 测试开始处理
    course_name = "DASE7503 Robotic system integration"
    session_date = "2025-01-09"
    txt_files = [Path("test1.txt"), Path("test2.txt")]
    
    success = manager.start_processing(course_name, session_date, txt_files)
    if success:
        print("✅ 开始处理会话成功")
    else:
        print("❌ 开始处理会话失败")
        return False
    
    # 测试更新处理步骤
    success = manager.update_processing_step(
        course_name, session_date, "processing_files",
        summary_generated=True
    )
    if success:
        print("✅ 更新处理步骤成功")
    else:
        print("❌ 更新处理步骤失败")
        return False
    
    # 测试标记文件处理
    success = manager.mark_file_processed(course_name, session_date, "test1.txt")
    if success:
        print("✅ 标记文件处理成功")
    else:
        print("❌ 标记文件处理失败")
        return False
    
    # 测试完成处理
    success = manager.complete_processing(course_name, session_date, True)
    if success:
        print("✅ 完成处理成功")
    else:
        print("❌ 完成处理失败")
        return False
    
    # 测试状态摘要
    summary = manager.get_status_summary()
    print(f"📊 状态摘要: {summary}")
    
    # 清理测试文件
    import shutil
    shutil.rmtree(temp_dir)
    
    return True


def test_file_naming():
    """测试文件命名规则"""
    print("\n🧪 测试文件命名规则...")
    
    # 创建测试配置
    config = AIConfig("test_naming_config.json")
    config.set("api.api_key", "test-key")
    config.set("api.base_url", "https://test.com/v1")
    
    # 创建AI代理
    api_config = config.get_api_config()
    ai_agent = LectureAIAgent(
        api_key=api_config["api_key"],
        base_url=api_config["base_url"]
    )
    
    # 测试文件命名
    test_results = {
        "summary": "测试总结内容",
        "translation": "测试翻译内容",
        "session_date": "2025-01-09",
        "processed_at": "2025-01-09 10:30:00",
        "file_info": [{"name": "test1.txt", "size": 100}]
    }
    
    # 创建临时输出目录
    temp_dir = Path(tempfile.mkdtemp(prefix="naming_test_"))
    
    try:
        success = ai_agent.save_results("DASE7503 Robotic system integration", test_results, temp_dir)
        
        if success:
            print("✅ 文件保存成功")
            
            # 检查生成的文件
            summary_files = list(temp_dir.glob("*_summary.md"))
            translation_files = list(temp_dir.glob("*_translation.md"))
            status_files = list(temp_dir.glob("*_processing_status.json"))
            
            print(f"📁 生成的文件:")
            print(f"  总结文件: {len(summary_files)} 个")
            print(f"  翻译文件: {len(translation_files)} 个")
            print(f"  状态文件: {len(status_files)} 个")
            
            # 检查文件名格式
            if summary_files:
                filename = summary_files[0].name
                if "2025_01_09" in filename:
                    print("✅ 文件名包含日期信息")
                else:
                    print("❌ 文件名不包含日期信息")
                    return False
            
            return True
        else:
            print("❌ 文件保存失败")
            return False
            
    finally:
        # 清理测试文件
        import shutil
        shutil.rmtree(temp_dir)
        if config.config_file.exists():
            config.config_file.unlink()


def test_resume_functionality():
    """测试断点续存功能"""
    print("\n🧪 测试断点续存功能...")
    
    # 创建临时状态目录
    temp_dir = Path(tempfile.mkdtemp(prefix="resume_test_"))
    manager = ProcessingManager(temp_dir)
    
    course_name = "DASE7503 Robotic system integration"
    session_date = "2025-01-09"
    txt_files = [Path("test1.txt"), Path("test2.txt")]
    
    try:
        # 开始处理
        manager.start_processing(course_name, session_date, txt_files)
        
        # 模拟处理中断
        manager.update_processing_step(course_name, session_date, "processing_summary")
        
        # 检查是否可以恢复
        can_resume = manager.can_resume_processing(course_name, session_date)
        if can_resume:
            print("✅ 可以恢复处理")
        else:
            print("❌ 无法恢复处理")
            return False
        
        # 获取未完成的会话
        incomplete = manager.get_incomplete_sessions()
        if len(incomplete) == 1:
            print("✅ 正确识别未完成的会话")
        else:
            print("❌ 未正确识别未完成的会话")
            return False
        
        # 完成处理
        manager.complete_processing(course_name, session_date, True)
        
        # 检查完成后的状态
        can_resume_after = manager.can_resume_processing(course_name, session_date)
        if not can_resume_after:
            print("✅ 完成后无法再次恢复")
        else:
            print("❌ 完成后仍可恢复")
            return False
        
        return True
        
    finally:
        # 清理测试文件
        import shutil
        shutil.rmtree(temp_dir)


def test_date_extraction():
    """测试日期提取功能"""
    print("\n🧪 测试日期提取功能...")
    
    from main import LectureOrganizer
    
    organizer = LectureOrganizer()
    
    # 测试文件名
    test_files = [
        Path("2025_01_09_10_30_内录_会议模式_录音_1.txt"),
        Path("2025_01_09_11_45_内录_会议模式_录音_2.txt"),
        Path("invalid_filename.txt")
    ]
    
    extracted_date = organizer._extract_date_from_files(test_files)
    
    if extracted_date == "2025-01-09":
        print("✅ 日期提取成功")
        return True
    else:
        print(f"❌ 日期提取失败，得到: {extracted_date}")
        return False


def main():
    """运行所有测试"""
    print("=" * 60)
    print("🧪 新功能测试")
    print("=" * 60)
    
    tests = [
        ("处理状态管理器", test_processing_manager),
        ("文件命名规则", test_file_naming),
        ("断点续存功能", test_resume_functionality),
        ("日期提取功能", test_date_extraction)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 运行测试: {test_name}")
        try:
            if test_func():
                print(f"✅ {test_name} 测试通过")
                passed += 1
            else:
                print(f"❌ {test_name} 测试失败")
        except Exception as e:
            print(f"❌ {test_name} 测试出错: {e}")
            logger.error(f"测试 {test_name} 出错: {e}")
    
    print(f"\n📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过!")
    else:
        print("⚠️  部分测试失败，请检查代码")


if __name__ == "__main__":
    main()

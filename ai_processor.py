#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI处理器主程序
用于处理课程总结和翻译
"""

import sys
import os
from pathlib import Path
import logging

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import LectureOrganizer
from ai_agent import LectureAIAgent
from ai_config import AIConfig
from config import Config
from processing_manager import ProcessingManager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ai_processor.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def print_banner():
    """打印程序横幅"""
    print("=" * 60)
    print("🤖 课堂笔记AI处理器")
    print("=" * 60)
    print("使用AI生成课程总结和翻译")
    print()


def print_menu():
    """打印菜单"""
    print("\n请选择操作:")
    print("1. 处理所有课程")
    print("2. 处理指定课程")
    print("3. 检查配置")
    print("4. 更新API配置")
    print("5. 更新Prompt")
    print("6. 测试AI连接")
    print("7. 查看课程列表")
    print("8. 退出")
    print("-" * 40)


def check_ai_config(ai_config: AIConfig) -> bool:
    """检查AI配置"""
    print("\n🔍 检查AI配置...")
    
    # 验证配置
    errors = ai_config.validate_config()
    
    if errors:
        print("❌ 配置错误:")
        for key, error in errors.items():
            print(f"  - {key}: {error}")
        return False
    
    # 显示配置信息
    api_config = ai_config.get_api_config()
    print("✅ API配置:")
    print(f"  - 基础URL: {api_config['base_url']}")
    print(f"  - 模型: {api_config['model']}")
    print(f"  - 最大Token: {api_config['max_tokens']}")
    print(f"  - API密钥: {'已设置' if api_config['api_key'] else '未设置'}")
    
    text_config = ai_config.get_text_processing_config()
    print("✅ 文本处理配置:")
    print(f"  - 分块大小: {text_config['chunk_size']}")
    print(f"  - 分块重叠: {text_config['chunk_overlap']}")
    
    return True


def update_api_config(ai_config: AIConfig):
    """更新API配置"""
    print("\n🔧 更新API配置...")
    
    # 获取当前配置
    current_api_key = ai_config.get("api.api_key", "")
    current_base_url = ai_config.get("api.base_url", "")
    current_model = ai_config.get("api.model", "")
    current_max_tokens = ai_config.get("api.max_tokens", 4000)
    
    print(f"当前API密钥: {'已设置' if current_api_key else '未设置'}")
    new_api_key = input(f"输入新的API密钥 (回车保持当前): ").strip()
    if new_api_key:
        ai_config.set("api.api_key", new_api_key)
    
    print(f"当前基础URL: {current_base_url}")
    new_base_url = input(f"输入新的基础URL (回车保持当前): ").strip()
    if new_base_url:
        ai_config.set("api.base_url", new_base_url)
    
    print(f"当前模型: {current_model}")
    new_model = input(f"输入新的模型 (回车保持当前): ").strip()
    if new_model:
        ai_config.set("api.model", new_model)
    
    print(f"当前最大Token: {current_max_tokens}")
    new_max_tokens = input(f"输入新的最大Token (回车保持当前): ").strip()
    if new_max_tokens.isdigit():
        ai_config.set("api.max_tokens", int(new_max_tokens))
    
    # 保存配置
    if ai_config.save_config():
        print("✅ 配置已保存")
    else:
        print("❌ 配置保存失败")


def update_prompt(ai_config: AIConfig):
    """更新Prompt"""
    print("\n📝 更新Prompt...")
    
    print("1. 总结Prompt")
    print("2. 翻译Prompt")
    choice = input("选择要更新的Prompt (1-2): ").strip()
    
    if choice == "1":
        prompt_type = "summary"
        current_prompt = ai_config.get("prompts.summary", "")
    elif choice == "2":
        prompt_type = "translate"
        current_prompt = ai_config.get("prompts.translate", "")
    else:
        print("❌ 无效选择")
        return
    
    print(f"\n当前{prompt_type} Prompt:")
    print("-" * 40)
    print(current_prompt[:200] + "..." if len(current_prompt) > 200 else current_prompt)
    print("-" * 40)
    
    print(f"\n输入新的{prompt_type} Prompt (输入'END'结束):")
    new_prompt = ""
    while True:
        line = input()
        if line.strip() == "END":
            break
        new_prompt += line + "\n"
    
    if new_prompt.strip():
        ai_config.update_prompt(prompt_type, new_prompt.strip())
        if ai_config.save_config():
            print(f"✅ {prompt_type} Prompt已更新")
        else:
            print(f"❌ {prompt_type} Prompt更新失败")
    else:
        print("❌ Prompt不能为空")


def test_ai_connection(ai_config: AIConfig):
    """测试AI连接"""
    print("\n🧪 测试AI连接...")
    
    # 检查配置
    if not check_ai_config(ai_config):
        print("❌ 配置检查失败，无法测试连接")
        return
    
    try:
        # 创建AI代理
        api_config = ai_config.get_api_config()
        ai_agent = LectureAIAgent(
            api_key=api_config["api_key"],
            base_url=api_config["base_url"]
        )
        
        # 更新配置
        ai_agent.model = api_config["model"]
        ai_agent.max_tokens = api_config["max_tokens"]
        
        # 测试简单请求
        test_text = "This is a test message for AI connection."
        result = ai_agent.translate_text(test_text)
        
        if result:
            print("✅ AI连接测试成功!")
            print(f"测试结果: {result[:100]}...")
        else:
            print("❌ AI连接测试失败")
            
    except Exception as e:
        print(f"❌ AI连接测试失败: {e}")


def show_course_list():
    """显示课程列表"""
    print("\n📚 课程列表:")
    print("-" * 60)
    
    organizer = LectureOrganizer()
    target_path = organizer.target_path
    
    for course_name in organizer.course_schedule.keys():
        course_dir = target_path / course_name
        if course_dir.exists():
            txt_dir = course_dir / "raw_data" / "txt"
            wav_dir = course_dir / "raw_data" / "wav"
            
            txt_count = len(list(txt_dir.glob("*.txt"))) if txt_dir.exists() else 0
            wav_count = len(list(wav_dir.glob("*.wav"))) if wav_dir.exists() else 0
            
            # 检查是否已有AI处理结果
            summary_file = course_dir / f"{course_name}_summary.md"
            translation_file = course_dir / f"{course_name}_translation.md"
            
            ai_status = "✅ 已处理" if (summary_file.exists() and translation_file.exists()) else "⏳ 待处理"
            
            print(f"{course_name}")
            print(f"  📁 文件: {txt_count} txt, {wav_count} wav")
            print(f"  🤖 AI状态: {ai_status}")
            print()
        else:
            print(f"{course_name} - 目录不存在")
            print()


def process_single_course(ai_agent: LectureAIAgent, processing_manager: ProcessingManager):
    """处理单个课程"""
    print("\n📚 处理单个课程...")
    
    organizer = LectureOrganizer()
    target_path = organizer.target_path
    
    # 显示可用课程
    available_courses = []
    for course_name in organizer.course_schedule.keys():
        course_dir = target_path / course_name
        if course_dir.exists():
            txt_dir = course_dir / "raw_data" / "txt"
            if txt_dir.exists() and list(txt_dir.glob("*.txt")):
                available_courses.append(course_name)
    
    if not available_courses:
        print("❌ 没有找到可处理的课程")
        return
    
    print("可用课程:")
    for i, course_name in enumerate(available_courses, 1):
        print(f"{i}. {course_name}")
    
    try:
        choice = int(input(f"选择课程 (1-{len(available_courses)}): ")) - 1
        if 0 <= choice < len(available_courses):
            course_name = available_courses[choice]
            print(f"\n开始处理课程: {course_name}")
            
            success = organizer.process_course_with_ai(course_name, ai_agent, processing_manager)
            if success:
                print(f"✅ 课程 {course_name} 处理完成")
            else:
                print(f"❌ 课程 {course_name} 处理失败")
        else:
            print("❌ 无效选择")
    except ValueError:
        print("❌ 请输入有效数字")


def process_all_courses(ai_agent: LectureAIAgent, processing_manager: ProcessingManager):
    """处理所有课程"""
    print("\n📚 处理所有课程...")
    
    # 检查是否有未完成的处理
    incomplete_sessions = processing_manager.get_incomplete_sessions()
    if incomplete_sessions:
        print(f"⚠️  发现 {len(incomplete_sessions)} 个未完成的处理会话:")
        for session in incomplete_sessions:
            print(f"  - {session['course_name']} ({session['session_date']}) - {session['current_step']}")
        
        resume = input("是否继续未完成的处理? (y/N): ").strip().lower()
        if resume in ['y', 'yes']:
            print("🔄 继续未完成的处理...")
        else:
            print("❌ 跳过未完成的处理")
    
    # 确认操作
    confirm = input("确认处理所有课程? (y/N): ").strip().lower()
    if confirm not in ['y', 'yes']:
        print("❌ 操作已取消")
        return
    
    organizer = LectureOrganizer()
    results = {}
    
    for course_name in organizer.course_schedule.keys():
        course_dir = organizer.target_path / course_name
        if course_dir.exists():
            results[course_name] = organizer.process_course_with_ai(course_name, ai_agent, processing_manager)
        else:
            print(f"课程 {course_name} 目录不存在，跳过")
            results[course_name] = False
    
    print("\n📊 处理结果:")
    success_count = 0
    for course_name, success in results.items():
        status = "✅ 成功" if success else "❌ 失败"
        print(f"  {course_name}: {status}")
        if success:
            success_count += 1
    
    print(f"\n总计: {success_count}/{len(results)} 个课程处理成功")
    
    # 显示状态摘要
    status_summary = processing_manager.get_status_summary()
    print(f"\n📈 处理状态摘要:")
    print(f"  总会话数: {status_summary['total_sessions']}")
    print(f"  已完成: {status_summary['completed_sessions']}")
    print(f"  失败: {status_summary['failed_sessions']}")
    print(f"  处理中: {status_summary['processing_sessions']}")


def main():
    """主程序"""
    print_banner()
    
    # 加载AI配置
    ai_config = AIConfig()
    
    # 从环境变量设置配置
    ai_config.setup_from_env()
    
    # 创建处理状态管理器
    processing_manager = ProcessingManager()
    
    while True:
        print_menu()
        
        try:
            choice = input("请输入选项 (1-8): ").strip()
            
            if choice == '1':
                # 检查配置
                if not check_ai_config(ai_config):
                    print("❌ 请先配置API密钥")
                    continue
                
                # 创建AI代理
                api_config = ai_config.get_api_config()
                ai_agent = LectureAIAgent(
                    api_key=api_config["api_key"],
                    base_url=api_config["base_url"]
                )
                ai_agent.model = api_config["model"]
                ai_agent.max_tokens = api_config["max_tokens"]
                
                process_all_courses(ai_agent, processing_manager)
                
            elif choice == '2':
                # 检查配置
                if not check_ai_config(ai_config):
                    print("❌ 请先配置API密钥")
                    continue
                
                # 创建AI代理
                api_config = ai_config.get_api_config()
                ai_agent = LectureAIAgent(
                    api_key=api_config["api_key"],
                    base_url=api_config["base_url"]
                )
                ai_agent.model = api_config["model"]
                ai_agent.max_tokens = api_config["max_tokens"]
                
                process_single_course(ai_agent, processing_manager)
                
            elif choice == '3':
                check_ai_config(ai_config)
                
            elif choice == '4':
                update_api_config(ai_config)
                
            elif choice == '5':
                update_prompt(ai_config)
                
            elif choice == '6':
                test_ai_connection(ai_config)
                
            elif choice == '7':
                show_course_list()
                
            elif choice == '8':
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

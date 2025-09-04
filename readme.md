这是一个用于总结课堂笔记的项目，用于将录音笔存储的文件进行归类整理。

录音存储的文件路径为："/Users/kangkanghaolan/Downloads"
文件结构树为：
2025_09_04_10_25_内录_会议模式_录音_1
    - 2025_09_04_10_25_内录_会议模式_录音_1.txt
    - 2025_09_04_10_25_内录_会议模式_录音_1.wav

2025_09_04_11_23_内录_会议模式_录音
    - 2025_09_04_11_23_内录_会议模式_录音.txt
    - 2025_09_04_11_23_内录_会议模式_录音.wav

目前我的课程时间如下
课程	时间
DASE7503 Robotic system integration	周四 10:00 12:50
DASE7507-1A Frontiers in robotics and intelligent systems	周四 15:00-17:50
DASE7501-1A Robot modelling, planning and control	周四 19:00-21:50
DASE7137-1A Virtual reality and applications	周五 15:00-17:50
CIVL7023 Industrialized construction with automation and robotics	周五19:00-21:20

你需要根据文件夹里面包含的时间信息，自动与相应的课程做配对（按照星期来配对）

你需要把文件整理到以下路径
目标存储路径：/Users/kangkanghaolan/Documents/HKU/lecture_note

你需要按照课程名称分类，在课程名称的文件夹下，移动相应的txt和wav，并且确保每次添加是以append的形式进行添加，而不删除原有的文件。
文件结构树为：
    课程名称
        - summary(暂时先放着)
        - raw_data
          - txt
          - wav

你需要进行文件的移动，需要把原文件包括文件夹进行清理。
我的系统是macos


我想把每一个txt里面的都通过大模型进行课程总结，每节课可能会存在多个txt文件，你需要帮我拼接起来。
对了，不只是需要有summary，还要有tranlate（将英文翻译为中文）。
请你自主编写prompt给这个agent，也请你留个更改prompt的接口。
翻译这块，因为一节课长度往往在3h，你可以考虑把文字做拆分，分而治之。另外你也可以调整agent的max token数。
我打算使用gpt-4o这个模型
请你根据以下 example进行api的调用：
···
from openai import OpenAI
client = OpenAI(
    base_url='https://az.gptplus5.com/v1',
    # sk-xxx替换为自己的key
    api_key='sk-xxx'
)
completion = client.chat.completions.create(
  model="gpt-4o",
  messages=[
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Hello!"}
  ]
)
print(completion.choices[0].message)
···

因为我这个并不是官方的接口，你需要注意请求地址的区别，但是其他的是没问题的。
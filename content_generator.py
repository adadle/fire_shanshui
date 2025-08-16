# coding = utf-8
"""
生成每个章节固定内容，节省从exccel拷贝标题、URL
"""

s='''
租房的乐趣（2021.9）   https://www.douban.com/note/812602796/
心不静时可以读读这篇（2021.9）  https://www.douban.com/note/813295952/
生命的体悟（2021.11）  https://www.douban.com/note/819692770/
“劳碌命”的虚无症（2021.12）  https://www.douban.com/note/821346158/
人生不易（2021.12）   https://www.douban.com/note/794840486/
这一年的复盘（2021.12） https://www.douban.com/note/822007208/
真实地活着（2022.1）   https://www.douban.com/note/823981521/
人怎么在这乱糟糟的世界活得舒服些（2022.11）   https://www.douban.com/note/840622888/
苦海的容器与轮转（2022.12）   https://www.douban.com/note/841922068/
退休五年的总结（2023.3） https://www.douban.com/note/845589297/
乐在其中地生活（2023.3） https://www.douban.com/note/846925622/
养狗十日谈（2023.6）   https://www.douban.com/note/850535426/
精神世界的养护建议（2023.7）   https://www.douban.com/note/851385003/
随笔分享（2023.11）   https://www.douban.com/note/856368725/
退休六年的些许分享（2024.2）   https://www.douban.com/note/859552104/
关于迷茫焦虑的分享（2024.3）   https://www.douban.com/note/859779952/
一切安好（2024.6）    https://www.douban.com/note/863685651/
私信汇总答疑（2024.7）  https://www.douban.com/note/864518593/
把玩余生（2024.9）    https://www.douban.com/doubanapp/dispatch/note/866025249 
随笔（2024.10） https://www.douban.com/doubanapp/dispatch/note/866912426
2025年初随笔    https://www.douban.com/note/869460570/?_i=4497681goLWiHz
退休七年的总结（2025.03）    https://www.douban.com/note/871420866/?_i=4497727goLWiHz
'''

idx = 1
for x in s.split('\n'):
    if not x:
        continue
    title, https, url = x.partition('https')
    template = f'''NO.{idx}: {title}\n原文链接: {https}+{url}'''
    print(template)
    idx +=1
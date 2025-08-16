# coding = utf-8
"""
解析山水居士公开发表的文章标题及url链接
changelog:
1、2025-04-13 将`生活分享`模块的内容更新至最新内容，新增两篇文章；至此不再向后更新，完成收集FIRE 7年生活分享内容，另外已检查其他模块内容，
均为豆瓣内容的最新版本
"""

import re
import pandas as pd

life_notes='''
从零存款到成功FIRE三年（2020.11）
https://www.douban.com/doubanapp/dispatch?uri=/group/topic/202752994 
准备FIRE路上的五大坑（2020.11）
https://www.douban.com/group/topic/202972363/?_i=44562196e14e79f
退休后生活重点与未来目标（2020.11）https://www.douban.com/doubanapp/dispatch?uri=/group/topic/203003345
如何渡过退休后的“戒断期”（2020.11）
https://www.douban.com/doubanapp/dispatch?uri=/group/topic/202874030
退休前后各方面的变化（2020.12）
https://www.douban.com/doubanapp/dispatch?uri=/group/topic/203538907
关于FIRE的答案都在这里（2020.12）
https://www.douban.com/doubanapp/dispatch?uri=/group/topic/203661164
为退休后的生活提前搭建良好的朋友圈（2020.12）
https://www.douban.com/doubanapp/dispatch?uri=/group/topic/204314028
退休三年的一些体悟（2021.2）
https://www.douban.com/group/topic/211689022/
送给组里正在追求自由的你（2021.2）
https://www.douban.com/group/topic/212064703/
同步思想、身体与现状（2021.2）
https://www.douban.com/note/794159607/
余生做一名有趣的修士（2021.3）
https://www.douban.com/note/797638454/
选择FIRE——为了远离烦恼（2021.3）https://www.douban.com/group/topic/215115088/
退休后“避祸List”（2021.3）
https://www.douban.com/note/798697920/
幸福生活指南（2021.3）
https://www.douban.com/group/topic/216209704/
生命的乐趣在于新的体验（2021.4）
https://www.douban.com/note/800893979/
聊聊通胀、房产与股市（2021.5）
https://www.douban.com/group/topic/250073275/?_i=4038888330f04e1
股市的陷阱
https://www.douban.com/note/846154484/
逃出缺少生活乐趣的焦虑社会（2021.5）
https://www.douban.com/note/801670578/
独居之人如何面对大病与死亡（上）https://www.douban.com/note/801777113/
独居之人如何面对大病与死亡（下）
https://www.douban.com/note/801792899/
FIRE组已退休人员观察报告（2021.6）
https://www.douban.com/group/topic/231809999/
退休后的三次人生高点（2021.6）
https://www.douban.com/note/805591355/
35岁后，我所倚重的一项能力（2021.7）
https://www.douban.com/group/topic/236433903/
关于FIRE生活的近期思考（2021.7）
https://www.douban.com/note/807331992/
给缺少菜谱的朋友们做个分享（2021.7）
https://www.douban.com/group/topic/240343009/
租房的乐趣（2021.9）
https://www.douban.com/note/812602796/
心不静时可以读读这篇（2021.9）
https://www.douban.com/note/813295952/
生命的体悟（2021.11）
https://www.douban.com/note/819692770/
“劳碌命”的虚无症（2021.12）
https://www.douban.com/note/821346158/
人生不易（2021.12）
https://www.douban.com/note/794840486/
这一年的复盘（2021.12）
https://www.douban.com/note/822007208/
真实地活着（2022.1）
https://www.douban.com/note/823981521/
人怎么在这乱糟糟的世界活得舒服些（2022.11）
https://www.douban.com/note/840622888/
苦海的容器与轮转（2022.12）
https://www.douban.com/note/841922068/
退休五年的总结（2023.3）
https://www.douban.com/note/845589297/
乐在其中地生活（2023.3）
https://www.douban.com/note/846925622/
养狗十日谈（2023.6）
https://www.douban.com/note/850535426/
精神世界的养护建议（2023.7）
https://www.douban.com/note/851385003/
随笔分享（2023.11）
https://www.douban.com/note/856368725/
退休六年的些许分享（2024.2）
https://www.douban.com/note/859552104/
关于迷茫焦虑的分享（2024.3）
https://www.douban.com/note/859779952/
一切安好（2024.6）
https://www.douban.com/note/863685651/
私信汇总答疑（2024.7）
https://www.douban.com/note/864518593/
把玩余生（2024.9）
https://www.douban.com/doubanapp/dispatch/note/866025249 
随笔（2024.10）
https://www.douban.com/doubanapp/dispatch/note/866912426
2025年初随笔
https://www.douban.com/note/869460570/?_i=4497681goLWiHz
退休七年的总结（2025.03）
https://www.douban.com/note/871420866/?_i=4497727goLWiHz
'''

sojourn_notes='''
有一种玩法叫“走城”
https://www.douban.com/group/topic/212182316/
我的苍山隐士之旅（2018）https://www.douban.com/group/topic/209728277/
在三亚生活两年多的感受（2019—2021）
https://www.douban.com/group/topic/212780271/
出发倒计时（2021）
https://www.douban.com/note/800969118/
再出发（2021）
https://www.douban.com/note/802157222/
出行小结（2021）
https://www.douban.com/note/803420987/
庐山行（2021）
https://www.douban.com/note/803949816/
杭州行（2021）
https://www.douban.com/note/805123021/
出行总结（2021）
https://www.douban.com/note/806846960/
昆明旅居生活小结与随笔（2022）
https://www.douban.com/note/837813466/
互联网的尘世外，活在这座小城中（2022）
https://www.douban.com/note/841525984/
大理旅居攻略（2022）
https://www.douban.com/note/840370758/
西双版纳闲游攻略（2023）
https://www.douban.com/note/845447843/
漫途人生—五城旅居攻略（2023）
https://www.douban.com/note/845301021/
昆明冬季体验汇总（2023）
https://www.douban.com/note/845859773/
'''

career_notes_s='''
实用思维与职场技巧手册
https://www.douban.com/note/847431656/
如何在人生道路上减少阻力与苦难
https://www.douban.com/note/847287404/
中大型企业的求职面试法则https://www.douban.com/note/807250610/
送给22—30岁的朋友们
https://www.douban.com/note/814249979/
就业焦虑与失业中如何应对
https://www.douban.com/note/845945299/
职场发展与人生困惑
https://www.douban.com/note/841998792/
有关职场规划的建议汇总
https://www.douban.com/note/841626996/
成功高管的十项为人特质https://www.douban.com/doubanapp/dispatch?uri=/note/788659607/
职场与留学的建议汇总
https://www.douban.com/note/846859131/
一些关于移民海外的理性建议
https://www.douban.com/note/841673984/
聊聊我对留学和移民的看法
https://www.douban.com/note/806326772/
直面人生与职场的迷茫
https://www.douban.com/note/822360040/
“职场”之三段跳槽经历的感悟
https://www.douban.com/note/806598212/
职场问题底层原因解析
https://www.douban.com/note/806710259/
职场工作技巧与焦虑缓解分享
https://www.douban.com/note/806099148/
想拥有从未有过的东西,须先做从未做过的事情
https://www.douban.com/note/805820831/
觉醒——认知层级的提升
https://www.douban.com/note/796235653/
解决麻烦的13条技巧分享
https://www.douban.com/note/814713523/
矛盾论
https://www.douban.com/note/797890318/
如果你认为平凡是痛苦的
https://www.douban.com/note/792696974/
记“公司冲击上市这六年”
https://www.douban.com/note/797196049/
两条重要的社会生存法则
https://www.douban.com/note/797064565/
'''

social_obersvr='''
现在与未来
https://www.douban.com/note/829729695/
股市的陷阱
https://www.douban.com/note/846154484/
一份社会观察报告
https://www.douban.com/note/846381721/
最近咨询的感悟分享（2021.11）
https://www.douban.com/note/819372776/
私信答复汇总（2022.7）
https://www.douban.com/note/834880722/
私信汇总答疑（2022.10）
https://www.douban.com/note/839422789/
私信汇总答疑（2022.11）
https://www.douban.com/note/840426313/
私信汇总答疑（2023.3）
https://www.douban.com/note/846275678/
最近咨询建议汇总（2023.5）
https://www.douban.com/note/848958258/
咨询简集与私信答疑汇总（2023.6）https://www.douban.com/note/849725676/
中年人相聚的闲聊汇总
https://www.douban.com/note/848611779/
关于人与人之间的那些烦恼
https://www.douban.com/note/839652274/
成人世界经验汇总
https://www.douban.com/note/835346413/
处世之道的体悟
https://www.douban.com/note/835400144/
俗世生活的体悟分享
https://www.douban.com/note/820627881/
家庭生活观察分享
https://www.douban.com/note/822949656/
一份社会观察报告
https://www.douban.com/people/216159123/status/3690974533/?_i=4444924030f04e1
人生没有一劳永逸
https://www.douban.com/note/847063080/
To be continued
https://www.douban.com/note/846780437/
概念化的事物是如何被利用和伤害我们的
https://www.douban.com/note/797205151/
活法儿
https://www.douban.com/note/834974001/
我们好像手机
https://www.douban.com/note/835198506/
支撑内心的力量源泉
https://www.douban.com/note/833816403/
人生的修行如何开始
https://www.douban.com/note/814471438/
破解人心的矛盾与痛苦https://www.douban.com/note/792283964/
谈“意志-情绪-状态-境遇-命运”的关系链
https://www.douban.com/note/804724220/
金钱至上的魔咒https://www.douban.com/group/topic/244911768/
爱讲故事也爱听故事的人类
https://www.douban.com/note/806005857/
思想的迷失与困惑
https://www.douban.com/note/809913354/
原生家庭
https://www.douban.com/note/812841327/
成长过程的痛苦解析
https://www.douban.com/note/813584332/
普世价值观下的标配幸福都是坑https://www.douban.com/doubanapp/dispatch/note/789563207
关于当代人精神世界匮乏的思考https://www.douban.com/note/798832009/
跳出轮回看世界
https://www.douban.com/note/829825025/
一份婚恋观察报告
https://www.douban.com/note/794078213/
婚姻制度的演变
https://www.douban.com/note/797755695/
男女之间的“情话”
https://www.douban.com/note/810106913/
情爱的“毒瘾”
https://www.douban.com/note/821079095/
我们要给孩子留下什么样的“财富”
https://www.douban.com/note/809112788/
谈教育
https://www.douban.com/note/800518474/
成年人的债
https://www.douban.com/note/834637809/
拼爹
https://www.douban.com/note/800687208/
“老”
https://www.douban.com/note/797540557/
奶头乐文化的危害
https://www.douban.com/doubanapp/dispatch/note/789438207
请君入瓮
https://www.douban.com/doubanapp/dispatch?uri=/note/787586426/
网络廉价 切莫当真
https://www.douban.com/note/801142901/
信息与人性
https://www.douban.com/note/801579442/
观湖有感
https://www.douban.com/note/801321639/
体验零娱乐
https://www.douban.com/note/798186014/
网络随笔
https://www.douban.com/note/842935828/
现代社会的财富计算方法
https://www.douban.com/note/811154655/
公路
https://www.douban.com/note/794355140/
电梯
https://www.douban.com/note/796168064/
避免“被归类”的人生
https://www.douban.com/note/811250706/
朋友想出家了
https://www.douban.com/note/797117504/
宗教信仰三问三答
https://www.douban.com/note/797756749/
人生目标不等于普世价值观的“标配幸福”
https://www.douban.com/note/792556527/
别让中年的你痛恨现在年轻的你
https://www.douban.com/doubanapp/dispatch/note/789121206
被“挤压”的困境
https://www.douban.com/note/806504798/
如果别人无法重复你的人生就无权评判
https://www.douban.com/note/805912554/
To a 年轻的豆瓣同学
https://www.douban.com/people/216159123/status/3360655431/
'''

people_research='''
情绪的产生与化解
https://www.douban.com/note/849102290/
如何化解“痛苦、无聊、孤独”
https://www.douban.com/note/806935618/
“人”
https://www.douban.com/note/797384393/
人与人之间永存的博弈https://www.douban.com/note/808998511/
人性的冰山一角
https://www.douban.com/note/800513261/
人性
https://www.douban.com/doubanapp/dispatch/note/789337960/
人心如云
https://www.douban.com/note/801839204/
“爱”
https://www.douban.com/note/800521092/
'''

self_development='''
我是一个中了命运头奖的幸运儿
https://www.douban.com/note/797030318/
你能依靠的只有你自己 https://www.douban.com/doubanapp/dispatch/note/789003448
驯化烦恼的“我”
https://www.douban.com/note/848202917/
聊聊经常被问及的“孤独”
https://www.douban.com/note/838105383/
利己的最高境界是利他 https://www.douban.com/doubanapp/dispatch/note/789816060
经历—反思—体悟—输出
https://www.douban.com/note/800060580/
如何说服父母自己想不婚丁克
https://www.douban.com/note/793239235/
年龄大了能保证我们宁静与柔和的是智慧和财富
https://www.douban.com/note/800439097/
'''

world_observation='''
人世间
https://www.douban.com/note/848006368/
念念相叠 不见净土
https://www.douban.com/note/842190865/
人生迷宫
https://www.douban.com/note/801220014/
出世者说https://www.douban.com/note/827864576/
砸个痛快
https://www.douban.com/note/809511166/
人生的美在于远离
https://www.douban.com/note/811550269/
思想的迷失与困惑
https://www.douban.com/note/809913354/
如果把人生比做电脑https://www.douban.com/doubanapp/dispatch?uri=/note/789248682/
拼凑“幸福人生”的图画？
https://www.douban.com/note/812993158/
人生的意义是什么？
https://www.douban.com/note/805729151/
解读人生的实相https://www.douban.com/doubanapp/dispatch/note/788561734
解读Death
https://www.douban.com/note/808739553/
此心不惑
https://www.douban.com/note/811731358/
三十岁后的TOP 5“奢侈品”
https://www.douban.com/note/793499094/
我是谁（上）——三面镜中的“我”
https://www.douban.com/note/800172874/
我是谁（中）——如何塑造“内我镜”中的精神世界
https://www.douban.com/note/800248148/
我是谁（下）——为什么做社会镜与旁人镜中的自己看似更容易https://www.douban.com/note/800288715/
避免“被归类”的人生
https://www.douban.com/note/811250706/
人生的麻烦
https://www.douban.com/note/796583993/
生命是一块彩泥https://www.douban.com/note/803015165/
我眼中的哲学
https://www.douban.com/note/806414548/
什么是自由
https://www.douban.com/note/793301086/
谈思考
https://www.douban.com/note/807084040/
被PS了的记忆
https://www.douban.com/note/798319502/
感受拼图https://www.douban.com/note/804242980/
免费
https://www.douban.com/doubanapp/dispatch?uri=/note/787477887/
'''

daily_notes='''
<a class="link" href="https://www.douban.com/people/216159123/status/3824335460/?_i=73224915e5764fc" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/4077113778/?_i=73224520e5764fc" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/4037842730/?_i=73224550e5764fc" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3806007668/?_i=53617260ad0be37" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3838524027/?_i=53617202ad0be37" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3820594212/?_i=53617222ad0be37" rel="nofollow">山水居士的广播</a> </p><p data-align="">
<a class="link" href="https://www.douban.com/people/216159123/status/3646129182/?_i=3978974430f04e1" rel="nofollow">山水居士的广播</a> </p><p data-align="">
<a class="link" href="https://www.douban.com/people/216159123/status/3666329853/?_i=3978969530f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3662035686/?_i=3978113630f04e1" rel="nofollow">山水居士的广播</a> </p><p data-align="">
<a class="link" href="https://www.douban.com/people/216159123/status/3665234213/?_i=3978965130f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3659355628/?_i=3955701530f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3627739341/?_i=3955711630f04e1" rel="nofollow">山水居士的广播</a>

<a class="link" href="https://www.douban.com/people/216159123/status/3499717111/?_i=4445205030f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3541400207/?_i=4445200430f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3547968830/?_i=4445197930f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3696737036/?_i=4445112330f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3694755075/?_i=4445113930f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3694400764/?_i=4445147630f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3683438688/?_i=4445150030f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3663042583/?_i=4445153230f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3658316291/?_i=4445160030f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3655390206/?_i=4445161830f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3652486173/?_i=4445163030f04e1" rel="nofollow">山水居士 说：尘世中人与人的关系就像岸边的浪涛，只要保持住那个安全的距离就能观赏...</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3650332747/?_i=4445164430f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3649242402/?_i=4445165830f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3642702674/?_i=4445167430f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3641673465/?_i=4445168730f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3634226089/?_i=4445171930f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3626776577/?_i=4445174830f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3575414715/?_i=4445182130f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3560758247/?_i=4445185430f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3557000261/?_i=4445188430f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3558328668/?_i=4445187330f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3284080501/?_i=4445212030f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/4161177317/?_i=783399610687c0d" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3637388408/?_i=4445170330f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3609557033/?_i=4445178630f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/people/216159123/status/3464374784/?_i=4445206830f04e1" rel="nofollow">山水居士的广播</a> 

<a class="link" href="https://www.douban.com/note/787414386/" rel="nofollow">空色空</a> 
<a class="link" href="https://www.douban.com/note/792107920/" rel="nofollow">勿烦</a> 
<a class="link" href="https://www.douban.com/note/786228675/" rel="nofollow">《富离》</a> 
<a class="link" href="https://www.douban.com/note/786636005/" rel="nofollow">《道》</a> </p>
                </div> 
'''

def parse_from_html(html_doc):
    """
    从HTML文本中截取元素，转成二元组(帖子标题，帖子URL)
    :param html_doc:
    :return:
    """
    return_val = []
    ll = html_doc.split('\n')
    for x in ll:
        pattern = r'<a.*?href="(.*?)".*?>(.*?)</a>'
        match = re.search(pattern, x)
        if match:
            url = match.group(1)  # 获取超链接
            note_title = match.group(2)  # 获取文本
            return_val.append((note_title, url))
    return return_val

def parse_from_str(note_str):
    """
    将文章列表，转成二元组(文章标题, 文章链接)
    :param note_str:
    :return:
    """
    return_val = []
    note_list = note_str.split('\n')
    for idx, val in enumerate(note_list):
        if not val:
            continue
        if not val.startswith('http'):
            if not 'http' in val:
                return_val.append((val, note_list[idx+1]))
            else:
                v = val.partition('https')
                return_val.append((v[0], v[1]+v[2]))
    return return_val

# 分主题结果
topic_dict= {
    'FIRE经验及生活分享': parse_from_str(life_notes),
    '旅居生活': parse_from_str(sojourn_notes),
    '职业经验': parse_from_str(career_notes_s),
    '社会观察': parse_from_str(social_obersvr),
    '探究\"人\"': parse_from_str(people_research),
    '个人成长': parse_from_str(self_development),
    '人世观察': parse_from_str(world_observation),
    '日常随笔': parse_from_html(daily_notes)
}


data = []
idx = 1
for category, val in topic_dict.items():
    for title, url in val:
        data.append([idx, category, title, url])
        idx += 1

df = pd.DataFrame(data, columns=['序号', '文章分类', '文章标题', '链接URL'])

df.to_excel('~/Documents/人物研究/山水居士/notes_v20250413.xlsx', index=False)







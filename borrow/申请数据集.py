import pandas as pd
import random

# 定义细分词库
COURSES = ["高等数学", "概率论", "操作系统", "数字信号处理", "马克思主义基本原理", "考研英语", "雅思听力"]
LABS = ["机器人实验室", "精密物理实验室", "人工智能中心", "化学分析室", "金工实习基地"]
COMPETITIONS = ["数学建模大赛", "互联网+", "挑战杯", "电子设计大赛", "ACM程序设计竞赛"]
CLUBS = ["大学生艺术团", "吉他社", "汉服社", "青年志愿者协会", "心理协会", "街舞社"]
ACTIVITIES = ["招新面试", "周年庆晚会", "团建活动", "社区支教", "草坪音乐节", "辩论赛"]
TOPICS = ["预防电信诈骗", "文明校园建设", "大学生职业规划", "传统文化传承"]


# 理由生成规则
def get_academic_reason():
    templates = [
        f"为了准备下周的{random.choice(COURSES)}考试，急需借用相关资料复习。",
        f"我是{random.choice(LABS)}的成员，本项目实验需要该设备支持。",
        f"正在参加{random.choice(COMPETITIONS)}，需要此资源进行模型测试。",
        f"毕业论文课题《基于{random.choice(TOPICS)}的研究》需要查阅此文献。",
        f"复习{random.choice(COURSES)}，课堂笔记不全，想借来参考。"
    ]
    return random.choice(templates)


def get_activity_reason():
    templates = [
        f"{random.choice(CLUBS)}准备举办{random.choice(ACTIVITIES)}，需要借用物资布置现场。",
        f"我们要录制一段关于{random.choice(TOPICS)}的宣传视频，需要相关器材。",
        f"学生会{random.choice(ACTIVITIES)}需要使用此资源，已获得辅导员批准。",
        f"作为{random.choice(CLUBS)}负责人，借用此资源用于社团内部培训。",
        f"{random.choice(ACTIVITIES)}彩排需要使用，用完后立即归还。"
    ]
    return random.choice(templates)


def get_invalid_reason():
    # 模拟各种乱填的情况
    junk = ["123456", "......", "aaaaaa", "测试测试", "test data", "哈哈哈", "。"]
    nonsense = ["今天天气不错，想借个东西玩玩。", "不知道写啥，随便填的。", "给过吧，求求了。", "我也不知道为什么要借。", "中午吃的红烧肉。"]
    too_short = ["想借", "借一下", "需要", "借用", "拿来", "急用"]
    return random.choice(junk + nonsense + too_short)


# 生成完整数据集
def create_dataset(total_size=1000):
    rows = []
    for _ in range(total_size):
        # 40% 学习类, 40% 活动类, 20% 无效类
        rand_val = random.random()
        if rand_val < 0.4:
            text = get_academic_reason()
            label = 1  # 合理
        elif rand_val < 0.8:
            text = get_activity_reason()
            label = 1  # 合理
        else:
            text = get_invalid_reason()
            label = 0  # 无效
        rows.append({"text": text, "label": label})

    return pd.DataFrame(rows)


# 执行生成
df = create_dataset(1000)
# 打乱顺序
df = df.sample(frac=1).reset_index(drop=True)
# 保存
df.to_csv("campus_borrow_dataset.csv", index=False, encoding="utf-8-sig")
print(f"✅ 已成功生成 1000 条数据集：campus_borrow_dataset.csv")
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学生成绩数据分析与可视化项目 - 简化版
跳过matplotlib图表显示，仅生成数据和分析报告
"""

import sys
import os

# 添加本地包路径
package_path = os.path.join(os.path.dirname(__file__), 'packages')
if os.path.exists(package_path):
    sys.path.insert(0, package_path)

# 尝试导入必要的包
try:
    import pandas as pd
    import numpy as np
    print("✅ 成功导入 pandas 和 numpy")
except ImportError as e:
    print(f"❌ 导入失败: {e}")
    print("尝试在线安装...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pandas", "numpy", "--quiet", "--no-warn-script-location", "--user"])
    import pandas as pd
    import numpy as np

# 设置随机种子保证可重复性
np.random.seed(42)

# ===================== 数据生成 =====================
def generate_student_data():
    """生成模拟学生成绩数据"""
    class_sizes = [45, 45]
    total_students = sum(class_sizes)
    
    student_ids = [f'STD{i+1:04d}' for i in range(total_students)]
    class_names = []
    for i, size in enumerate(class_sizes):
        class_names.extend([f'高一{(i+1):02d}班'] * size)
    
    last_names = ['张', '李', '王', '刘', '陈', '杨', '黄', '赵', '周', '吴', '徐', '孙', '马', '胡', '朱', '郭', '何', '高', '林', '罗']
    first_names = ['伟', '芳', '娜', '敏', '静', '丽', '强', '磊', '军', '洋', '勇', '艳', '杰', '涛', '明', '超', '秀', '华', '平', '刚']
    names = [np.random.choice(last_names) + np.random.choice(first_names) for _ in range(total_students)]
    genders = np.random.choice(['男', '女'], size=total_students, p=[0.52, 0.48])
    
    def generate_scores(mean, std, size, min_score=0, max_score=100):
        scores = np.random.normal(mean, std, size)
        scores = np.clip(scores, min_score, max_score)
        return np.round(scores, 1)
    
    chinese_scores = generate_scores(78, 10, total_students)
    math_scores = generate_scores(72, 15, total_students)
    english_scores = generate_scores(75, 12, total_students)
    physics_scores = generate_scores(70, 16, total_students)
    chemistry_scores = generate_scores(73, 14, total_students)
    biology_scores = generate_scores(76, 11, total_students)
    
    total_scores = np.round(chinese_scores + math_scores + english_scores + 
                           physics_scores + chemistry_scores + biology_scores, 1)
    avg_scores = np.round(total_scores / 6, 2)
    
    df = pd.DataFrame({
        '学号': student_ids, '姓名': names, '班级': class_names, '性别': genders,
        '语文': chinese_scores, '数学': math_scores, '英语': english_scores,
        '物理': physics_scores, '化学': chemistry_scores, '生物': biology_scores,
        '总分': total_scores, '平均分': avg_scores
    })
    
    return df

# ===================== 数据查看 =====================
def view_data_info(df):
    """查看数据基本信息"""
    print("\n" + "=" * 60)
    print("📊 数据基本信息")
    print("=" * 60)
    print(f"数据形状：{df.shape}")
    print(f"\n数据列名：{list(df.columns)}")
    print("\n前5行数据：")
    print(df.head())
    print("\n描述性统计：")
    print(df.describe().round(2))

# ===================== 指标计算 =====================
def calculate_metrics(df):
    """计算各项分析指标"""
    print("\n" + "=" * 60)
    print("📈 整体成绩概况")
    print("=" * 60)
    
    score_columns = ['语文', '数学', '英语', '物理', '化学', '生物']
    all_scores = df[score_columns]
    
    basic_stats = pd.DataFrame({
        '平均分': all_scores.mean().round(2),
        '最高分': all_scores.max(),
        '最低分': all_scores.min(),
        '标准差': all_scores.std().round(2)
    })
    print("各科成绩统计：")
    print(basic_stats)
    
    pass_rate = (all_scores >= 60).mean() * 100
    excellent_rate = (all_scores >= 85).mean() * 100
    
    rate_df = pd.DataFrame({
        '及格率(%)': pass_rate.round(2),
        '优秀率(%)': excellent_rate.round(2)
    })
    print("\n各科及格率和优秀率：")
    print(rate_df)
    
    total_stats = {
        '总分平均分': df['总分'].mean().round(2),
        '总分最高分': df['总分'].max(),
        '总分最低分': df['总分'].min(),
        '总分标准差': df['总分'].std().round(2)
    }
    print("\n总分统计：")
    for k, v in total_stats.items():
        print(f"{k}: {v}")
    
    return basic_stats, rate_df

# ===================== 特殊学生识别 =====================
def identify_special_students(df):
    """识别偏科学生、高分段学生、待进步学生"""
    print("\n" + "=" * 60)
    print("👥 特殊学生识别")
    print("=" * 60)
    
    score_columns = ['语文', '数学', '英语', '物理', '化学', '生物']
    
    # 高分段学生（前10%）
    top_10_percent = int(len(df) * 0.1)
    top_students = df.nlargest(top_10_percent, '总分')[['学号', '姓名', '班级', '总分', '平均分']]
    print(f"\n🏆 高分段学生（前10%，共{top_10_percent}人）：")
    print(top_students.to_string(index=False))
    
    # 待进步学生（后15%）
    bottom_15_percent = int(len(df) * 0.15)
    weak_students = df.nsmallest(bottom_15_percent, '总分')[['学号', '姓名', '班级', '总分', '平均分']]
    print(f"\n📉 待进步学生（后15%，共{bottom_15_percent}人）：")
    print(weak_students.to_string(index=False))
    
    # 偏科学生识别
    rank_df = df.copy()
    for col in score_columns:
        rank_df[f'{col}_排名'] = rank_df[col].rank(ascending=False, method='min')
    rank_df['总排名'] = rank_df['总分'].rank(ascending=False, method='min')
    
    biased_students = []
    for idx, row in rank_df.iterrows():
        for col in score_columns:
            rank_diff = row['总排名'] - row[f'{col}_排名']
            if abs(rank_diff) > 30:
                bias_type = "优势偏科" if rank_diff > 0 else "劣势偏科"
                biased_students.append({
                    '学号': row['学号'], '姓名': row['姓名'], '班级': row['班级'],
                    '偏科科目': col, '偏科类型': bias_type,
                    '总排名': int(row['总排名']), f'{col}排名': int(row[f'{col}_排名'])
                })
    
    biased_df = pd.DataFrame(biased_students).drop_duplicates(subset=['学号', '姓名', '偏科科目'])
    if not biased_df.empty:
        print("\n⚡ 偏科学生（排名差异>30名）：")
        print(biased_df.to_string(index=False))
    else:
        print("\n⚡ 未发现明显偏科学生")
    
    return top_students, weak_students, biased_df

# ===================== 结论总结 =====================
def generate_summary(df, basic_stats, rate_df, top_students, weak_students):
    """生成文字版成绩分析总结与教学建议"""
    print("\n" + "=" * 70)
    print("📝 成绩分析总结与教学建议")
    print("=" * 70)
    
    score_columns = ['语文', '数学', '英语', '物理', '化学', '生物']
    total_avg = df['总分'].mean().round(2)
    total_pass_rate = (df['总分'] >= 360).mean() * 100
    total_excellent_rate = (df['总分'] >= 510).mean() * 100
    
    summary = f"""
📊 成绩分析总结报告
{'='*50}

一、整体情况概述
本次考试覆盖高一年级2个班级共{len(df)}名学生，考试科目为语文、数学、英语、物理、化学、生物六科，
总分满分为600分。全年级总平均分为{total_avg}分，及格率（总分≥360分）为{total_pass_rate:.1f}%，
优秀率（总分≥510分）为{total_excellent_rate:.1f}%。

二、各科成绩分析
"""
    for subject in score_columns:
        avg = basic_stats.loc[subject, '平均分']
        pass_r = rate_df.loc[subject, '及格率(%)']
        excellent_r = rate_df.loc[subject, '优秀率(%)']
        summary += f"  {subject}：平均分{avg}分，及格率{pass_r:.1f}%，优秀率{excellent_r:.1f}%\n"
    
    hardest_subject = basic_stats['平均分'].idxmin()
    easiest_subject = basic_stats['平均分'].idxmax()
    lowest_pass = rate_df['及格率(%)'].idxmin()
    highest_pass = rate_df['及格率(%)'].idxmax()
    
    summary += f"""
  其中，{hardest_subject}平均分最低，为{basic_stats.loc[hardest_subject, '平均分']}分；
  {easiest_subject}平均分最高，为{basic_stats.loc[easiest_subject, '平均分']}分。
  及格率方面，{lowest_pass}最低（{rate_df.loc[lowest_pass, '及格率(%)']:.1f}%），
  {highest_pass}最高（{rate_df.loc[highest_pass, '及格率(%)']:.1f}%）。

三、班级与性别差异分析
"""
    class_avg = df.groupby('班级')['总分'].mean().round(2)
    summary += f"  各班总分平均分：\n"
    for cls, avg in class_avg.items():
        summary += f"  - {cls}：{avg}分\n"
    
    gender_avg = df.groupby('性别')['总分'].mean().round(2)
    summary += f"\n  性别总分平均分对比：\n"
    for gender, avg in gender_avg.items():
        summary += f"  - {gender}生：{avg}分\n"
    
    summary += f"""
四、教学建议
{'='*50}

1. 针对{hardest_subject}和{lowest_pass}：
   - 这两门科目成绩相对不理想，建议教师分析教学难点，加强基础知识讲解
   - 增加课堂互动和练习，关注中下游学生的理解情况
   - 考虑组织专题复习和补差辅导

2. 针对待进步学生（共{len(weak_students)}人）：
   - 建立学困生档案，进行个性化辅导
   - 分析学生薄弱科目，制定针对性提升计划
   - 鼓励学生建立学习信心，采用分层教学策略

3. 针对高分段学生（共{len(top_students)}人）：
   - 提供拓展性学习资源，满足高层次学习需求
   - 鼓励参与学科竞赛活动
   - 发挥榜样作用，组织学习经验分享

4. 针对偏科学生：
   - 建立偏科学生跟踪机制
   - 对于优势偏科学生，引导全面发展
   - 对于劣势偏科学生，加强薄弱科目补习

5. 整体教学策略：
   - 关注学生性别差异带来的学习特点
   - 加强科目间的融合教学，提升综合能力
   - 定期进行学情分析，及时调整教学方案
   - 加强家校合作，共同促进学生成长

{'='*50}
报告生成时间：{pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    print(summary)
    
    with open('成绩分析总结报告.txt', 'w', encoding='utf-8') as f:
        f.write(summary)
    print("✅ 文字版分析报告已保存为：成绩分析总结报告.txt")

# ===================== 主函数 =====================
def main():
    print("🚀 开始执行学生成绩数据分析项目...")
    
    # 1. 数据生成
    df = generate_student_data()
    print("✅ 数据生成完成！")
    
    # 2. 数据查看
    view_data_info(df)
    
    # 3. 指标计算
    basic_stats, rate_df = calculate_metrics(df)
    
    # 4. 特殊学生识别
    top_students, weak_students, biased_df = identify_special_students(df)
    
    # 5. 结论总结
    generate_summary(df, basic_stats, rate_df, top_students, weak_students)
    
    # 保存原始数据
    df.to_csv('学生成绩数据.csv', index=False, encoding='utf-8-sig')
    print("\n✅ 原始数据已保存为：学生成绩数据.csv")
    print("\n🎉 学生成绩数据分析项目执行完成！")

if __name__ == '__main__':
    main()

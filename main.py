#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学生成绩数据分析与可视化项目
项目主题：学生考试成绩综合分析与可视化
适用场景：班级/年级考试成绩分析、学情分析、教师教学辅助工具
"""

# 首先处理包导入问题
import sys
import subprocess
import importlib
import os

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

def install_and_import(package, import_name=None):
    """动态安装并导入包"""
    if import_name is None:
        import_name = package
    try:
        return importlib.import_module(import_name)
    except ImportError:
        print(f"正在安装 {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--quiet", "--no-warn-script-location"])
        return importlib.import_module(import_name)

# 安装/导入所需包
pd = install_and_import('pandas')
np = install_and_import('numpy')
mpl = install_and_import('matplotlib')
sns = install_and_import('seaborn')

from matplotlib import rcParams

# 配置matplotlib中文显示
rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
rcParams['axes.unicode_minus'] = False

# 设置随机种子保证可重复性
np.random.seed(42)

plt = mpl.pyplot

# ===================== 模块1：数据生成 =====================
def generate_student_data():
    """
    生成模拟学生成绩数据
    返回：包含学生成绩的DataFrame
    """
    # 班级设置：2个班级，每个班级45人
    class_sizes = [45, 45]
    total_students = sum(class_sizes)
    
    # 生成基本信息
    student_ids = [f'STD{i+1:04d}' for i in range(total_students)]
    class_names = []
    for i, size in enumerate(class_sizes):
        class_names.extend([f'高一{(i+1):02d}班'] * size)
    
    # 生成姓名（模拟）
    last_names = ['张', '李', '王', '刘', '陈', '杨', '黄', '赵', '周', '吴', '徐', '孙', '马', '胡', '朱', '郭', '何', '高', '林', '罗']
    first_names = ['伟', '芳', '娜', '敏', '静', '丽', '强', '磊', '军', '洋', '勇', '艳', '杰', '涛', '明', '超', '秀', '华', '平', '刚']
    names = [np.random.choice(last_names) + np.random.choice(first_names) for _ in range(total_students)]
    
    # 生成性别
    genders = np.random.choice(['男', '女'], size=total_students, p=[0.52, 0.48])
    
    # 生成各科成绩（基于正态分布，模拟真实考试情况）
    def generate_scores(mean, std, size, min_score=0, max_score=100):
        scores = np.random.normal(mean, std, size)
        scores = np.clip(scores, min_score, max_score)
        return np.round(scores, 1)
    
    # 不同科目设置不同的难度和标准差
    chinese_scores = generate_scores(78, 10, total_students)    # 语文：平均分78，标准差10
    math_scores = generate_scores(72, 15, total_students)       # 数学：平均分72，标准差15（区分度大）
    english_scores = generate_scores(75, 12, total_students)    # 英语：平均分75，标准差12
    physics_scores = generate_scores(70, 16, total_students)    # 物理：平均分70，标准差16
    chemistry_scores = generate_scores(73, 14, total_students)  # 化学：平均分73，标准差14
    biology_scores = generate_scores(76, 11, total_students)    # 生物：平均分76，标准差11
    
    # 计算总分和平均分
    total_scores = np.round(chinese_scores + math_scores + english_scores + 
                           physics_scores + chemistry_scores + biology_scores, 1)
    avg_scores = np.round(total_scores / 6, 2)
    
    # 构建DataFrame
    df = pd.DataFrame({
        '学号': student_ids,
        '姓名': names,
        '班级': class_names,
        '性别': genders,
        '语文': chinese_scores,
        '数学': math_scores,
        '英语': english_scores,
        '物理': physics_scores,
        '化学': chemistry_scores,
        '生物': biology_scores,
        '总分': total_scores,
        '平均分': avg_scores
    })
    
    return df


# ===================== 模块2：数据查看 =====================
def view_data_info(df):
    """
    查看数据基本信息
    """
    print("=" * 60)
    print("📊 数据基本信息")
    print("=" * 60)
    print(f"数据形状：{df.shape}")
    print(f"\n数据列名：{list(df.columns)}")
    print("\n前5行数据：")
    print(df.head())
    print("\n数据类型：")
    print(df.dtypes)
    print("\n描述性统计：")
    print(df.describe().round(2))
    print("=" * 60)


# ===================== 模块3：数据清洗 =====================
def clean_data(df):
    """
    数据清洗：检查并处理缺失值、异常值
    """
    print("\n" + "=" * 60)
    print("🧹 数据清洗")
    print("=" * 60)
    
    # 检查缺失值
    missing = df.isnull().sum()
    print(f"缺失值检查：\n{missing[missing > 0] if missing.any() else '无缺失值'}")
    
    # 检查成绩异常值（0-100分）
    score_columns = ['语文', '数学', '英语', '物理', '化学', '生物']
    for col in score_columns:
        outliers = df[(df[col] < 0) | (df[col] > 100)]
        if not outliers.empty:
            print(f"发现{col}异常值：{outliers[col].tolist()}，已修正")
            df[col] = df[col].clip(0, 100)
    
    # 重新计算总分和平均分
    df['总分'] = df[score_columns].sum(axis=1).round(1)
    df['平均分'] = (df['总分'] / 6).round(2)
    
    print("数据清洗完成！")
    print("=" * 60)
    return df


# ===================== 模块4：指标计算 =====================
def calculate_metrics(df):
    """
    计算各项分析指标
    """
    print("\n" + "=" * 60)
    print("📈 整体成绩概况")
    print("=" * 60)
    
    score_columns = ['语文', '数学', '英语', '物理', '化学', '生物']
    all_scores = df[score_columns]
    
    # 基本统计指标
    basic_stats = pd.DataFrame({
        '平均分': all_scores.mean().round(2),
        '最高分': all_scores.max(),
        '最低分': all_scores.min(),
        '标准差': all_scores.std().round(2)
    })
    print("各科成绩统计：")
    print(basic_stats)
    
    # 及格率（>=60分）和优秀率（>=85分）
    pass_rate = (all_scores >= 60).mean() * 100
    excellent_rate = (all_scores >= 85).mean() * 100
    
    rate_df = pd.DataFrame({
        '及格率(%)': pass_rate.round(2),
        '优秀率(%)': excellent_rate.round(2)
    })
    print("\n各科及格率和优秀率：")
    print(rate_df)
    
    # 总分统计
    total_stats = {
        '总分平均分': df['总分'].mean().round(2),
        '总分最高分': df['总分'].max(),
        '总分最低分': df['总分'].min(),
        '总分标准差': df['总分'].std().round(2)
    }
    print("\n总分统计：")
    for k, v in total_stats.items():
        print(f"{k}: {v}")
    
    print("=" * 60)
    return basic_stats, rate_df


# ===================== 模块5：可视化 =====================
def visualize_data(df):
    """
    生成所有可视化图表
    """
    score_columns = ['语文', '数学', '英语', '物理', '化学', '生物']
    
    # 创建画布布局
    fig = plt.figure(figsize=(20, 25))
    fig.suptitle('高一学生成绩数据分析报告', fontsize=20, y=0.99)
    
    # 1. 各科成绩分布直方图
    ax1 = plt.subplot(4, 2, 1)
    df[score_columns].plot(kind='hist', bins=15, alpha=0.7, ax=ax1, density=True)
    ax1.set_title('各科成绩分布直方图', fontsize=14)
    ax1.set_xlabel('分数')
    ax1.set_ylabel('密度')
    ax1.legend()
    
    # 2. 各科成绩箱线图
    ax2 = plt.subplot(4, 2, 2)
    sns.boxplot(data=df[score_columns], ax=ax2)
    ax2.set_title('各科成绩箱线图', fontsize=14)
    ax2.set_ylabel('分数')
    ax2.tick_params(axis='x', rotation=45)
    
    # 3. 科目相关性热力图
    ax3 = plt.subplot(4, 2, 3)
    corr = df[score_columns].corr()
    sns.heatmap(corr, annot=True, cmap='coolwarm', center=0, ax=ax3, fmt='.2f')
    ax3.set_title('科目成绩相关性热力图', fontsize=14)
    
    # 4. 班级成绩对比
    ax4 = plt.subplot(4, 2, 4)
    class_compare = df.groupby('班级')[score_columns].mean()
    class_compare.plot(kind='bar', ax=ax4, rot=0)
    ax4.set_title('各班各科平均分对比', fontsize=14)
    ax4.set_ylabel('平均分')
    ax4.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    
    # 5. 性别成绩对比
    ax5 = plt.subplot(4, 2, 5)
    gender_compare = df.groupby('性别')[score_columns].mean()
    gender_compare.plot(kind='bar', ax=ax5, rot=0)
    ax5.set_title('性别各科平均分对比', fontsize=14)
    ax5.set_ylabel('平均分')
    
    # 6. 总分分数段分布饼图
    ax6 = plt.subplot(4, 2, 6)
    # 定义分数段
    bins = [0, 360, 420, 480, 601]  # 不及格：<360，及格：360-420，良好：420-480，优秀：>=480
    labels = ['不及格(<360)', '及格(360-420)', '良好(420-480)', '优秀(>=480)']
    df['总分等级'] = pd.cut(df['总分'], bins=bins, labels=labels, right=False)
    grade_dist = df['总分等级'].value_counts()
    colors = ['#ff9999', '#ffcc99', '#99ff99', '#66b3ff']
    ax6.pie(grade_dist, labels=grade_dist.index, autopct='%1.1f%%', colors=colors, startangle=90)
    ax6.set_title('总分分数段分布', fontsize=14)
    ax6.axis('equal')
    
    # 7. 班级总分分布箱线图
    ax7 = plt.subplot(4, 2, 7)
    sns.boxplot(x='班级', y='总分', data=df, ax=ax7)
    ax7.set_title('各班级总分分布箱线图', fontsize=14)
    ax7.set_ylabel('总分')
    
    # 8. 性别总分分布箱线图
    ax8 = plt.subplot(4, 2, 8)
    sns.boxplot(x='性别', y='总分', data=df, ax=ax8)
    ax8.set_title('不同性别总分分布箱线图', fontsize=14)
    ax8.set_ylabel('总分')
    
    # 调整布局
    plt.tight_layout(rect=[0, 0.02, 1, 0.97])
    plt.savefig('成绩分析报告.png', dpi=300, bbox_inches='tight')
    print("\n可视化图表已保存为：成绩分析报告.png")
    
    # 显示图表（非阻塞）
    plt.show(block=False)
    plt.pause(2)


# ===================== 模块6：特殊学生识别 =====================
def identify_special_students(df):
    """
    识别偏科学生、高分段学生、待进步学生
    """
    print("\n" + "=" * 60)
    print("👥 特殊学生识别")
    print("=" * 60)
    
    score_columns = ['语文', '数学', '英语', '物理', '化学', '生物']
    
    # 1. 高分段学生（总分前10%）
    top_10_percent = int(len(df) * 0.1)
    top_students = df.nlargest(top_10_percent, '总分')[['学号', '姓名', '班级', '总分', '平均分']]
    print(f"\n🏆 高分段学生（前10%，共{top_10_percent}人）：")
    print(top_students.to_string(index=False))
    
    # 2. 待进步学生（总分后15%）
    bottom_15_percent = int(len(df) * 0.15)
    weak_students = df.nsmallest(bottom_15_percent, '总分')[['学号', '姓名', '班级', '总分', '平均分']]
    print(f"\n📉 待进步学生（后15%，共{bottom_15_percent}人）：")
    print(weak_students.to_string(index=False))
    
    # 3. 偏科学生识别（某科成绩排名与总排名差异较大）
    # 计算各科排名和总排名
    rank_df = df.copy()
    for col in score_columns:
        rank_df[f'{col}_排名'] = rank_df[col].rank(ascending=False, method='min')
    rank_df['总排名'] = rank_df['总分'].rank(ascending=False, method='min')
    
    # 识别偏科：某科排名远高于/低于总排名（差异超过30名）
    biased_students = []
    for idx, row in rank_df.iterrows():
        for col in score_columns:
            rank_diff = row['总排名'] - row[f'{col}_排名']
            if abs(rank_diff) > 30:
                bias_type = "优势偏科" if rank_diff > 0 else "劣势偏科"
                biased_students.append({
                    '学号': row['学号'],
                    '姓名': row['姓名'],
                    '班级': row['班级'],
                    '偏科科目': col,
                    '偏科类型': bias_type,
                    '总排名': int(row['总排名']),
                    f'{col}排名': int(row[f'{col}_排名'])
                })
    
    biased_df = pd.DataFrame(biased_students).drop_duplicates(subset=['学号', '姓名', '偏科科目'])
    if not biased_df.empty:
        print("\n⚡ 偏科学生（排名差异>30名）：")
        print(biased_df.to_string(index=False))
    else:
        print("\n⚡ 未发现明显偏科学生")
    
    print("=" * 60)
    return top_students, weak_students, biased_df


# ===================== 模块7：结论总结与教学建议 =====================
def generate_summary(df, basic_stats, rate_df, top_students, weak_students):
    """
    生成文字版成绩分析总结与教学建议
    """
    print("\n" + "=" * 70)
    print("📝 成绩分析总结与教学建议")
    print("=" * 70)
    
    score_columns = ['语文', '数学', '英语', '物理', '化学', '生物']
    total_avg = df['总分'].mean().round(2)
    total_pass_rate = (df['总分'] >= 360).mean() * 100  # 60分*6科=360分
    total_excellent_rate = (df['总分'] >= 510).mean() * 100  # 85分*6科=510分
    
    summary = f"""
📊 成绩分析总结报告
{'='*50}

一、整体情况概述
本次考试覆盖高一年级2个班级共{len(df)}名学生，考试科目为语文、数学、英语、物理、化学、生物六科，
总分满分为600分。全年级总平均分为{total_avg}分，及格率（总分≥360分）为{total_pass_rate:.1f}%，
优秀率（总分≥510分）为{total_excellent_rate:.1f}%。

二、各科成绩分析
"""
    # 添加各科详细分析
    for subject in score_columns:
        avg = basic_stats.loc[subject, '平均分']
        pass_r = rate_df.loc[subject, '及格率(%)']
        excellent_r = rate_df.loc[subject, '优秀率(%)']
        summary += f"  {subject}：平均分{avg}分，及格率{pass_r:.1f}%，优秀率{excellent_r:.1f}%\n"
    
    # 找出最难和最简单科目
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
    # 班级对比
    class_avg = df.groupby('班级')['总分'].mean().round(2)
    summary += f"  各班总分平均分：\n"
    for cls, avg in class_avg.items():
        summary += f"  - {cls}：{avg}分\n"
    
    # 性别对比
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
    
    # 保存到文件
    with open('成绩分析总结报告.txt', 'w', encoding='utf-8') as f:
        f.write(summary)
    print("文字版分析报告已保存为：成绩分析总结报告.txt")
    print("=" * 70)


# ===================== 主函数 =====================
def main():
    """
    主函数：执行完整的数据分析流程
    """
    print("🚀 开始执行学生成绩数据分析与可视化项目...")
    
    # 1. 数据生成
    df = generate_student_data()
    print("✅ 数据生成完成！")
    
    # 2. 数据查看
    view_data_info(df)
    
    # 3. 数据清洗
    df = clean_data(df)
    
    # 4. 指标计算
    basic_stats, rate_df = calculate_metrics(df)
    
    # 5. 可视化
    visualize_data(df)
    
    # 6. 特殊学生识别
    top_students, weak_students, biased_df = identify_special_students(df)
    
    # 7. 结论总结与教学建议
    generate_summary(df, basic_stats, rate_df, top_students, weak_students)
    
    # 保存原始数据
    df.to_csv('学生成绩数据.csv', index=False, encoding='utf-8-sig')
    print("\n✅ 原始数据已保存为：学生成绩数据.csv")
    print("\n🎉 学生成绩数据分析与可视化项目执行完成！")
    
    # 保持图表显示
    plt.show()


if __name__ == '__main__':
    main()

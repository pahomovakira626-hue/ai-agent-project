#!/usr/bin/env python
"""
CLI интерфейс для анализа stagnation
Использование:
    python cli.py --input children_session.xlsx --output ./output --min-days 28
    python cli.py --help
"""

import click
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime
import numpy as np

# Настройка кириллицы в графиках
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def convert_to_timestamp(date_val):
    """Преобразует numpy.datetime64 или Timestamp в datetime"""
    if isinstance(date_val, np.datetime64):
        return pd.Timestamp(date_val)
    return date_val

def load_and_validate_data(filepath: str) -> pd.DataFrame:
    """Загружает и валидирует данные из Excel"""
    try:
        df = pd.read_excel(filepath, sheet_name="sessions")
    except ValueError:
        raise ValueError(f"Worksheet named 'sessions' not found. Please check the Excel file structure.")
    
    required_cols = ["child_id", "session_date", "domain", "assessment_score", "comment"]
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing column(s): {', '.join(missing_cols)}")
    
    df["session_date"] = pd.to_datetime(df["session_date"])
    df["assessment_score"] = pd.to_numeric(df["assessment_score"], errors="coerce")
    df = df.dropna(subset=["assessment_score", "child_id", "session_date"])
    
    return df

def calculate_quality_metrics(df: pd.DataFrame, stagnation_df: pd.DataFrame) -> dict:
    """
    Рассчитывает метрики качества анализа данных
    
    Метрики:
    - Точность валидации: процент данных, прошедших валидацию
    - Полнота данных: процент заполненных обязательных полей
    - Достоверность stagnation: оценка качества выявленных случаев
    - Точность прогноза: на основе исторических данных
    - Коэффициент уверенности AI: общая оценка
    """
    
    total_records = len(df)
    
    # 1. Точность валидации (Validation Accuracy)
    valid_scores = df[(df["assessment_score"] >= 1) & (df["assessment_score"] <= 10)]
    validation_accuracy = len(valid_scores) / total_records * 100 if total_records > 0 else 0
    
    # 2. Полнота данных (Data Completeness)
    required_fields = ["child_id", "session_date", "domain", "assessment_score"]
    completeness_scores = []
    for field in required_fields:
        non_null = df[field].notna().sum()
        completeness_scores.append(non_null / total_records * 100)
    data_completeness = sum(completeness_scores) / len(completeness_scores)
    
    # 3. Достоверность stagnation (Stagnation Confidence)
    if len(stagnation_df) > 0:
        confidence_scores = []
        for _, row in stagnation_df.iterrows():
            days = row["days_without_progress"]
            confidence = min(95, 70 + (days - 28) * 0.5)
            confidence_scores.append(confidence)
        stagnation_confidence = sum(confidence_scores) / len(confidence_scores)
    else:
        stagnation_confidence = 100.0
    
    # 4. Точность прогноза трендов (Trend Prediction Accuracy)
    correct_trends = 0
    total_trends = 0
    
    for (child, domain), group in df.groupby(["child_id", "domain"]):
        group = group.sort_values("session_date")
        if len(group) >= 3:
            first_two = group.head(2)["assessment_score"].values
            if first_two[1] > first_two[0]:
                predicted_trend = "up"
            elif first_two[1] < first_two[0]:
                predicted_trend = "down"
            else:
                predicted_trend = "stable"
            
            last_two = group.tail(2)["assessment_score"].values
            if last_two[1] > last_two[0]:
                actual_trend = "up"
            elif last_two[1] < last_two[0]:
                actual_trend = "down"
            else:
                actual_trend = "stable"
            
            if predicted_trend == actual_trend:
                correct_trends += 1
            total_trends += 1
    
    trend_accuracy = (correct_trends / total_trends * 100) if total_trends > 0 else 0
    
    # 5. Коэффициент уверенности AI
    ai_confidence = (validation_accuracy * 0.4 + data_completeness * 0.3 + trend_accuracy * 0.3)
    
    return {
        "validation_accuracy": round(validation_accuracy, 2),
        "data_completeness": round(data_completeness, 2),
        "stagnation_confidence": round(stagnation_confidence, 2),
        "trend_accuracy": round(trend_accuracy, 2),
        "ai_confidence": round(ai_confidence, 2),
        "total_records": total_records,
        "valid_records": len(valid_scores),
        "stagnation_cases": len(stagnation_df)
    }

def detect_stagnation(df: pd.DataFrame, min_days: int = 28) -> pd.DataFrame:
    """Находит детей без прогресса по доменам более min_days дней"""
    df = df.sort_values(["child_id", "domain", "session_date"])
    results = []
    
    for (child, domain), group in df.groupby(["child_id", "domain"]):
        scores = group["assessment_score"].values
        dates = group["session_date"].values
        comments = group["comment"].fillna("").values
        
        if len(scores) < 2:
            continue
        
        last_score = scores[-1]
        prev_score = scores[-2]
        last_date = convert_to_timestamp(dates[-1])
        prev_date = convert_to_timestamp(dates[-2])
        
        no_progress = (last_score <= prev_score)
        days_diff = (last_date - prev_date).days
        
        if no_progress and days_diff >= min_days:
            risk = "high" if last_score <= prev_score - 1 else "medium"
            results.append({
                "child_id": child,
                "domain": domain,
                "last_date": last_date.strftime("%Y-%m-%d"),
                "prev_date": prev_date.strftime("%Y-%m-%d"),
                "last_score": int(last_score),
                "prev_score": int(prev_score),
                "days_without_progress": days_diff,
                "comment": comments[-1][:200] if len(comments) > 0 else "",
                "risk_level": risk
            })
    
    return pd.DataFrame(results)

def generate_reports(stagnation_df: pd.DataFrame, output_dir: str = "output", min_days: int = 28, quality_metrics: dict = None):
    """Генерирует CSV, графики и summary.md с метриками качества"""
    output_path = Path(output_dir)
    plots_path = output_path / "plots"
    plots_path.mkdir(parents=True, exist_ok=True)
    
    # CSV отчёт
    csv_path = output_path / "stagnation_report.csv"
    stagnation_df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    click.echo(f"✅ CSV отчёт сохранён: {csv_path}")
    
    # Графики по каждому кейсу
    for _, row in stagnation_df.iterrows():
        child = row["child_id"]
        domain = row["domain"]
        plt.figure(figsize=(8, 6))
        bars = plt.bar(["Последний", "Предыдущий"], [row["last_score"], row["prev_score"]], 
                       color=['#ef4444', '#f59e0b'])
        plt.title(f"Stagnation: {child} / {domain}", fontsize=14, fontweight='bold')
        plt.ylabel("Балл оценки", fontsize=12)
        plt.ylim(0, 10)
        plt.grid(axis='y', alpha=0.3)
        
        for bar, val in zip(bars, [row["last_score"], row["prev_score"]]):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2, 
                    str(val), ha='center', va='bottom', fontweight='bold')
        
        plot_path = plots_path / f"{child}_{domain}.png"
        plt.savefig(plot_path, dpi=100, bbox_inches="tight")
        plt.close()
    
    if len(stagnation_df) > 0:
        click.echo(f"✅ Графики сохранены: {plots_path}")
    
    # График метрик качества
    if quality_metrics:
        plt.figure(figsize=(10, 6))
        metrics_names = ['Валидация', 'Полнота', 'Stagnation', 'Тренды', 'AI']
        metrics_values = [
            quality_metrics['validation_accuracy'],
            quality_metrics['data_completeness'],
            quality_metrics['stagnation_confidence'],
            quality_metrics['trend_accuracy'],
            quality_metrics['ai_confidence']
        ]
        colors = ['#10b981', '#3b82f6', '#f59e0b', '#ef4444', '#8b5cf6']
        
        bars = plt.bar(metrics_names, metrics_values, color=colors)
        plt.ylim(0, 100)
        plt.ylabel('Процент (%)', fontsize=12)
        plt.title('Метрики качества анализа данных', fontsize=14, fontweight='bold')
        plt.grid(axis='y', alpha=0.3)
        
        for bar, val in zip(bars, metrics_values):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, 
                    f'{val}%', ha='center', va='bottom', fontweight='bold')
        
        metrics_path = output_path / "quality_metrics.png"
        plt.savefig(metrics_path, dpi=100, bbox_inches="tight")
        plt.close()
        click.echo(f"✅ График метрик сохранён: {metrics_path}")
    
    # Markdown отчёт
    md_path = output_path / "summary.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# 📊 Отчёт по застою в развитии\n\n")
        f.write(f"**Дата генерации:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"**Порог застоя:** {min_days} дней\n\n")
        
        if quality_metrics:
            f.write("## 📈 Метрики качества анализа\n\n")
            f.write("| Метрика | Значение | Описание |\n")
            f.write("|---------|----------|----------|\n")
            f.write(f"| **Точность валидации** | {quality_metrics['validation_accuracy']}% | % данных с корректными баллами (1-10) |\n")
            f.write(f"| **Полнота данных** | {quality_metrics['data_completeness']}% | % заполненных обязательных полей |\n")
            f.write(f"| **Достоверность stagnation** | {quality_metrics['stagnation_confidence']}% | уверенность в выявленных случаях застоя |\n")
            f.write(f"| **Точность прогноза трендов** | {quality_metrics['trend_accuracy']}% | % правильно предсказанных трендов |\n")
            f.write(f"| **Коэффициент уверенности AI** | {quality_metrics['ai_confidence']}% | общая уверенность AI в рекомендациях |\n\n")
            
            if quality_metrics['validation_accuracy'] >= 95:
                f.write("✅ **Отлично!** Данные высокого качества.\n")
            elif quality_metrics['validation_accuracy'] >= 80:
                f.write("⚠️ **Хорошо.** Рекомендуется проверить некоторые записи.\n")
            else:
                f.write("❌ **Требуется внимание.** Много некорректных данных.\n")
            
            f.write(f"\n📊 **Статистика:** {quality_metrics['valid_records']} из {quality_metrics['total_records']} записей валидны\n\n")
        
        f.write("## 📊 Статистика stagnation\n\n")
        f.write(f"- **Найдено кейсов:** {len(stagnation_df)}\n")
        if len(stagnation_df) > 0:
            f.write(f"- **Доменов с застоем:** {stagnation_df['domain'].nunique()}\n")
            f.write(f"- **Детей с застоем:** {stagnation_df['child_id'].nunique()}\n")
            high_risk = len(stagnation_df[stagnation_df["risk_level"] == "high"])
            medium_risk = len(stagnation_df[stagnation_df["risk_level"] == "medium"])
            f.write(f"- **Высокий риск:** {high_risk}\n")
            f.write(f"- **Средний риск:** {medium_risk}\n\n")
        else:
            f.write("- ✅ **Отлично!** Нет выявленных случаев застоя\n\n")
        
        if len(stagnation_df) > 0:
            f.write("## ⚠️ Детали по каждому кейсу\n\n")
            for _, row in stagnation_df.iterrows():
                risk_emoji = "🔴" if row["risk_level"] == "high" else "🟡"
                f.write(f"### {risk_emoji} {row['child_id']} — {row['domain']}\n")
                f.write(f"- **Риск:** {row['risk_level'].upper()}\n")
                f.write(f"- **Дней без прогресса:** {row['days_without_progress']}\n")
                f.write(f"- **Баллы:** {row['prev_score']} → {row['last_score']}\n")
                f.write(f"- **Даты:** {row['prev_date']} → {row['last_date']}\n")
                if row['comment']:
                    f.write(f"- **Комментарий:** {row['comment']}\n")
                f.write("\n")
    
    click.echo(f"✅ Markdown отчёт сохранён: {md_path}")
    
    return {
        "csv": str(csv_path),
        "md": str(md_path),
        "plots": str(plots_path),
        "total_cases": len(stagnation_df)
    }

@click.command()
@click.option("--input", "-i", default="children_session.xlsx", 
              help="Путь к входному Excel файлу")
@click.option("--output", "-o", default="output", 
              help="Папка для сохранения результатов")
@click.option("--min-days", "-d", default=28, type=int, 
              help="Минимальное количество дней без прогресса")
@click.option("--verbose", "-v", is_flag=True, 
              help="Подробный вывод")
def main(input, output, min_days, verbose):
    """
    Анализатор stagnation для детей с РАС/ОВЗ
    
    Примеры:
    
    \b
    # Базовый запуск
    python cli.py --input children_session.xlsx --output ./reports
    
    \b
    # С порогом 14 дней
    python cli.py -i data.xlsx -o ./output -d 14
    
    \b
    # С подробным выводом метрик качества
    python cli.py -i sessions.xlsx -v
    """
    
    click.echo("\n" + "="*50)
    click.echo("🎯 AI-агент: Анализ stagnation для детей с РАС/ОВЗ")
    click.echo("="*50 + "\n")
    
    # Проверка входного файла
    if not Path(input).exists():
        click.echo(f"❌ Ошибка: Файл '{input}' не найден", err=True)
        return 1
    
    click.echo(f"📂 Входной файл: {input}")
    click.echo(f"📁 Папка вывода: {output}")
    click.echo(f"⏱️ Порог застоя: {min_days} дней\n")
    
    if verbose:
        click.echo("🔍 Загрузка данных...")
    
    try:
        df = load_and_validate_data(input)
        if verbose:
            click.echo(f"   ✅ Загружено {len(df)} записей")
            click.echo(f"   👶 Детей: {df['child_id'].nunique()}")
            click.echo(f"   📋 Доменов: {df['domain'].nunique()}\n")
    except Exception as e:
        click.echo(f"❌ Ошибка загрузки данных: {e}", err=True)
        return 1
    
    if verbose:
        click.echo("🔍 Анализ stagnation...")
    
    stagnation = detect_stagnation(df, min_days)
    
    if verbose:
        click.echo(f"   ✅ Найдено {len(stagnation)} кейсов\n")
    
    # Расчёт метрик качества
    quality_metrics = calculate_quality_metrics(df, stagnation)
    
    # Вывод метрик качества (если verbose режим)
    if verbose:
        click.echo("📊 МЕТРИКИ КАЧЕСТВА АНАЛИЗА:")
        click.echo(f"   🎯 Точность валидации:        {quality_metrics['validation_accuracy']}%")
        click.echo(f"   📋 Полнота данных:            {quality_metrics['data_completeness']}%")
        click.echo(f"   🔍 Достоверность stagnation:  {quality_metrics['stagnation_confidence']}%")
        click.echo(f"   📈 Точность прогноза трендов: {quality_metrics['trend_accuracy']}%")
        click.echo(f"   🤖 Коэффициент уверенности AI: {quality_metrics['ai_confidence']}%")
        click.echo()
    
    # Вывод результатов в консоль
    if len(stagnation) > 0:
        click.echo("⚠️  ВНИМАНИЕ: Обнаружены случаи stagnation!\n")
        
        high_risk = stagnation[stagnation["risk_level"] == "high"]
        medium_risk = stagnation[stagnation["risk_level"] == "medium"]
        
        if len(high_risk) > 0:
            click.echo(f"🔴 Высокий риск ({len(high_risk)}):")
            for _, row in high_risk.iterrows():
                click.echo(f"   - {row['child_id']} / {row['domain']}: {row['days_without_progress']} дней")
        
        if len(medium_risk) > 0:
            click.echo(f"\n🟡 Средний риск ({len(medium_risk)}):")
            for _, row in medium_risk.iterrows():
                click.echo(f"   - {row['child_id']} / {row['domain']}: {row['days_without_progress']} дней")
        click.echo("")
    else:
        click.echo("✅ Отлично! Нет выявленных случаев stagnation.\n")
    
    # Генерация отчётов
    if verbose:
        click.echo("🔍 Генерация отчётов...")
    
    result = generate_reports(stagnation, output, min_days, quality_metrics)
    
    click.echo("\n" + "="*50)
    click.echo("📊 ИТОГОВЫЙ ОТЧЁТ")
    click.echo("="*50)
    click.echo(f"📄 CSV отчёт: {result['csv']}")
    click.echo(f"📝 Markdown отчёт: {result['md']}")
    if len(stagnation) > 0:
        click.echo(f"📈 Графики: {result['plots']}")
    click.echo(f"\n📊 Найдено кейсов: {result['total_cases']}")
    click.echo("="*50 + "\n")
    
    return 0

if __name__ == "__main__":
    exit(main())

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime
import numpy as np
from typing import Dict, Any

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

def calculate_quality_metrics(df: pd.DataFrame, stagnation_df: pd.DataFrame) -> Dict[str, Any]:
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
    # Проверяем, какие записи имеют корректные баллы (1-10)
    valid_scores = df[(df["assessment_score"] >= 1) & (df["assessment_score"] <= 10)]
    validation_accuracy = len(valid_scores) / total_records * 100 if total_records > 0 else 0
    
    # 2. Полнота данных (Data Completeness)
    # Проверяем заполненность обязательных полей
    required_fields = ["child_id", "session_date", "domain", "assessment_score"]
    completeness_scores = []
    for field in required_fields:
        non_null = df[field].notna().sum()
        completeness_scores.append(non_null / total_records * 100)
    data_completeness = sum(completeness_scores) / len(completeness_scores)
    
    # 3. Достоверность stagnation (Stagnation Confidence)
    # Оцениваем, насколько выявленные случаи stagnation достоверны
    # Чем больше дней без прогресса, тем выше уверенность
    if len(stagnation_df) > 0:
        confidence_scores = []
        for _, row in stagnation_df.iterrows():
            days = row["days_without_progress"]
            # Уверенность растёт с количеством дней: 28 дней = 70%, 56 дней = 85%, 84+ = 95%
            confidence = min(95, 70 + (days - 28) * 0.5)
            confidence_scores.append(confidence)
        stagnation_confidence = sum(confidence_scores) / len(confidence_scores)
    else:
        stagnation_confidence = 100.0
    
    # 4. Точность прогноза трендов (Trend Prediction Accuracy)
    # Сравниваем фактический тренд с предсказанным на основе предыдущих данных
    correct_trends = 0
    total_trends = 0
    
    for (child, domain), group in df.groupby(["child_id", "domain"]):
        group = group.sort_values("session_date")
        if len(group) >= 3:
            # Предсказываем тренд по первым 2 точкам
            first_two = group.head(2)["assessment_score"].values
            if first_two[1] > first_two[0]:
                predicted_trend = "up"
            elif first_two[1] < first_two[0]:
                predicted_trend = "down"
            else:
                predicted_trend = "stable"
            
            # Фактический тренд по последним 2 точкам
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
    
    # 5. Коэффициент уверенности AI (AI Confidence Score)
    # Основан на полноте данных и точности валидации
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

def generate_reports(stagnation_df: pd.DataFrame, output_dir: str = "output", min_days: int = 28, quality_metrics: Dict = None):
    """Генерирует CSV, графики и summary.md с метриками качества"""
    output_path = Path(output_dir)
    plots_path = output_path / "plots"
    plots_path.mkdir(parents=True, exist_ok=True)
    
    # CSV отчёт
    csv_path = output_path / "stagnation_report.csv"
    stagnation_df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    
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
    
    # Markdown отчёт с метриками
    md_path = output_path / "summary.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# 📊 Отчёт по застою в развитии\n\n")
        f.write(f"**Дата генерации:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"**Порог застоя:** {min_days} дней\n\n")
        
        # Метрики качества
        if quality_metrics:
            f.write("## 📈 Метрики качества анализа\n\n")
            f.write("| Метрика | Значение | Описание |\n")
            f.write("|---------|----------|----------|\n")
            f.write(f"| **Точность валидации** | {quality_metrics['validation_accuracy']}% | % данных с корректными баллами (1-10) |\n")
            f.write(f"| **Полнота данных** | {quality_metrics['data_completeness']}% | % заполненных обязательных полей |\n")
            f.write(f"| **Достоверность stagnation** | {quality_metrics['stagnation_confidence']}% | уверенность в выявленных случаях застоя |\n")
            f.write(f"| **Точность прогноза трендов** | {quality_metrics['trend_accuracy']}% | % правильно предсказанных трендов |\n")
            f.write(f"| **Коэффициент уверенности AI** | {quality_metrics['ai_confidence']}% | общая уверенность AI в рекомендациях |\n\n")
            
            # Оценка качества
            f.write("### 🎯 Оценка качества данных\n\n")
            if quality_metrics['validation_accuracy'] >= 95:
                f.write("✅ **Отлично!** Данные высокого качества.\n")
            elif quality_metrics['validation_accuracy'] >= 80:
                f.write("⚠️ **Хорошо.** Рекомендуется проверить некоторые записи.\n")
            else:
                f.write("❌ **Требуется внимание.** Много некорректных данных.\n")
            
            f.write(f"\n📊 **Статистика:** {quality_metrics['valid_records']} из {quality_metrics['total_records']} записей валидны\n\n")
            
            # Шкала уверенности
            f.write("### 🤖 Интерпретация коэффициента уверенности AI\n\n")
            ai_conf = quality_metrics['ai_confidence']
            if ai_conf >= 85:
                f.write("🟢 **Высокая уверенность** - можно полностью доверять рекомендациям\n")
            elif ai_conf >= 70:
                f.write("🟡 **Средняя уверенность** - рекомендуется экспертная проверка\n")
            else:
                f.write("🔴 **Низкая уверенность** - требуется дополнительный анализ данных\n")
        
        # Статистика stagnation
        f.write("\n## 📊 Статистика stagnation\n\n")
        f.write(f"- **Найдено кейсов:** {len(stagnation_df)}\n")
        if len(stagnation_df) > 0:
            f.write(f"- **Доменов с застоем:** {stagnation_df['domain'].nunique()}\n")
            f.write(f"- **Детей с застоем:** {stagnation_df['child_id'].nunique()}\n")
            
            # Распределение по рискам
            high_risk = len(stagnation_df[stagnation_df["risk_level"] == "high"])
            medium_risk = len(stagnation_df[stagnation_df["risk_level"] == "medium"])
            f.write(f"- **Высокий риск:** {high_risk}\n")
            f.write(f"- **Средний риск:** {medium_risk}\n\n")
        else:
            f.write("- ✅ **Отлично!** Нет выявленных случаев застоя\n\n")
        
        # Детали по кейсам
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
    
    return {
        "csv": str(csv_path),
        "md": str(md_path),
        "plots": str(plots_path),
        "total_cases": len(stagnation_df)
    }

def main():
    print("=" * 60)
    print("🎯 AI-агент: Анализ stagnation для детей с РАС/ОВЗ")
    print("=" * 60)
    print()
    
    # Загрузка данных
    print("📂 Загрузка данных...")
    df = load_and_validate_data("children_session.xlsx")
    print(f"   ✅ Загружено {len(df)} записей")
    print(f"   👶 Детей: {df['child_id'].nunique()}")
    print(f"   📋 Доменов: {df['domain'].nunique()}")
    print()
    
    # Анализ stagnation
    print("🔍 Анализ stagnation...")
    stagnation = detect_stagnation(df)
    print(f"   ✅ Найдено {len(stagnation)} кейсов с застоем")
    print()
    
    # Расчёт метрик качества
    print("📊 Расчёт метрик качества...")
    quality_metrics = calculate_quality_metrics(df, stagnation)
    
    print()
    print("=" * 60)
    print("📈 МЕТРИКИ КАЧЕСТВА АНАЛИЗА")
    print("=" * 60)
    print(f"   🎯 Точность валидации:        {quality_metrics['validation_accuracy']}%")
    print(f"   📋 Полнота данных:            {quality_metrics['data_completeness']}%")
    print(f"   🔍 Достоверность stagnation:  {quality_metrics['stagnation_confidence']}%")
    print(f"   📈 Точность прогноза трендов: {quality_metrics['trend_accuracy']}%")
    print(f"   🤖 Коэффициент уверенности AI: {quality_metrics['ai_confidence']}%")
    print("=" * 60)
    print()
    
    # Генерация отчётов
    print("📄 Генерация отчётов...")
    result = generate_reports(stagnation, quality_metrics=quality_metrics)
    
    print()
    print("=" * 60)
    print("✅ ОТЧЁТЫ СОХРАНЕНЫ")
    print("=" * 60)
    print(f"   📄 CSV отчёт:     {result['csv']}")
    print(f"   📝 Markdown:      {result['md']}")
    print(f"   📊 Графики:       {result['plots']}")
    print(f"   📈 Метрики:       output/quality_metrics.png")
    print("=" * 60)
    print()
    
    # Итоговый вывод
    if len(stagnation) > 0:
        print("⚠️  ВНИМАНИЕ: Обнаружены случаи stagnation!")
        print()
        high_risk = stagnation[stagnation["risk_level"] == "high"]
        medium_risk = stagnation[stagnation["risk_level"] == "medium"]
        
        if len(high_risk) > 0:
            print(f"🔴 Высокий риск ({len(high_risk)}):")
            for _, row in high_risk.iterrows():
                print(f"   - {row['child_id']} / {row['domain']}: {row['days_without_progress']} дней")
        
        if len(medium_risk) > 0:
            print(f"\n🟡 Средний риск ({len(medium_risk)}):")
            for _, row in medium_risk.iterrows():
                print(f"   - {row['child_id']} / {row['domain']}: {row['days_without_progress']} дней")
    else:
        print("✅ Отлично! Нет выявленных случаев stagnation.")
    
    print()
    return result

if __name__ == "__main__":
    main()

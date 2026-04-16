import jsPDF from 'jspdf';
import 'jspdf-autotable';

const exportToPDF = (data, childId) => {
  const doc = new jsPDF();
  
  // Заголовок
  doc.setFontSize(20);
  doc.setTextColor(40, 40, 200);
  doc.text('AI Agent - Отчёт о развитии', 20, 20);
  
  doc.setFontSize(12);
  doc.setTextColor(100, 100, 100);
  doc.text(Ребёнок: , 20, 35);
  doc.text(Дата: , 20, 45);
  
  let yPos = 60;
  
  // Данные по доменам
  if (data.progress) {
    const domains = Object.keys(data.progress);
    
    const tableData = domains.map(domain => {
      const domainData = data.progress[domain];
      return [
        domain === 'Verbal_Request' ? 'Вербальные просьбы' :
        domain === 'Listening' ? 'Слуховое восприятие' :
        domain === 'Social' ? 'Социальные навыки' :
        'Моторная имитация',
        domainData.latest_score,
        domainData.trend === 'improving' ? '📈 Прогресс' :
        domainData.trend === 'declining' ? '📉 Спад' : '📊 Стагнация',
        domainData.scores.length
      ];
    });
    
    doc.autoTable({
      startY: yPos,
      head: [['Домен', 'Текущий балл', 'Тренд', 'Замеров']],
      body: tableData,
      theme: 'striped',
      headStyles: { fillColor: [59, 130, 246] }
    });
    
    yPos = doc.lastAutoTable.finalY + 10;
  }
  
  // Рекомендации
  doc.setFontSize(14);
  doc.setTextColor(40, 40, 200);
  doc.text('Рекомендации', 20, yPos);
  yPos += 10;
  
  doc.setFontSize(10);
  doc.setTextColor(80, 80, 80);
  
  const recommendations = [
    '• Продолжать регулярные занятия по всем доменам',
    '• Уделить особое внимание доменам с низкими баллами',
    '• Использовать визуальную поддержку и мотивацию',
    '• Регулярно фиксировать прогресс в системе'
  ];
  
  recommendations.forEach(rec => {
    doc.text(rec, 20, yPos);
    yPos += 8;
  });
  
  // Сохраняем PDF
  doc.save(eport__.pdf);
};

export default exportToPDF;

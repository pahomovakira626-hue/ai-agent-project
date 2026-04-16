import React, { useState, useEffect } from 'react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const ChildProgressChart = ({ childId, token }) => {
  const [progress, setProgress] = useState(null);
  const [loading, setLoading] = useState(true);
  const [selectedDomain, setSelectedDomain] = useState(null);

  useEffect(() => {
    if (childId) {
      fetchChildProgress();
    }
  }, [childId]);

  const fetchChildProgress = async () => {
    try {
      const response = await fetch(http://localhost:8000/children/, {
        headers: { 'Authorization': Bearer  }
      });
      const data = await response.json();
      setProgress(data);
      if (data.progress) {
        const domains = Object.keys(data.progress);
        setSelectedDomain(domains[0]);
      }
    } catch (error) {
      console.error('Error fetching child progress:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="text-center py-8">Загрузка данных...</div>;
  if (!progress || !progress.progress) return <div className="text-center py-8">Нет данных для отображения</div>;

  const domains = Object.keys(progress.progress);
  const currentDomainData = selectedDomain ? progress.progress[selectedDomain] : null;
  
  const chartData = currentDomainData?.dates.map((date, idx) => ({
    date: new Date(date).toLocaleDateString('ru-RU'),
    score: currentDomainData.scores[idx],
    comment: currentDomainData.comments[idx]
  })) || [];

  const getTrendColor = (trend) => {
    if (trend === 'improving') return 'text-green-600';
    if (trend === 'declining') return 'text-red-600';
    return 'text-yellow-600';
  };

  const getTrendIcon = (trend) => {
    if (trend === 'improving') return '📈';
    if (trend === 'declining') return '📉';
    return '📊';
  };

  return (
    <div className="bg-white rounded-xl shadow-md p-6">
      <h3 className="text-xl font-bold text-gray-800 mb-2">
        {progress.child_id} - {progress.age} лет, {progress.diagnosis}
      </h3>
      
      <div className="mb-6">
        <label className="block text-sm font-medium text-gray-700 mb-2">Выберите домен:</label>
        <select
          value={selectedDomain}
          onChange={(e) => setSelectedDomain(e.target.value)}
          className="w-full md:w-64 px-3 py-2 border rounded-md focus:ring-2 focus:ring-blue-500"
        >
          {domains.map(domain => (
            <option key={domain} value={domain}>
              {domain === 'Verbal_Request' ? '🗣 Вербальные просьбы' :
               domain === 'Listening' ? '👂 Слуховое восприятие' :
               domain === 'Social' ? '🤝 Социальные навыки' :
               '🖐 Моторная имитация'}
            </option>
          ))}
        </select>
      </div>

      {currentDomainData && (
        <>
          <div className="grid grid-cols-3 gap-4 mb-6">
            <div className="bg-blue-50 rounded-lg p-3 text-center">
              <p className="text-sm text-gray-600">Текущий балл</p>
              <p className="text-2xl font-bold text-blue-600">{currentDomainData.latest_score}/10</p>
            </div>
            <div className="bg-gray-50 rounded-lg p-3 text-center">
              <p className="text-sm text-gray-600">Тренд</p>
              <p className={	ext-xl font-bold }>
                {getTrendIcon(currentDomainData.trend)} {currentDomainData.trend === 'improving' ? 'Прогресс' :
                 currentDomainData.trend === 'declining' ? 'Спад' : 'Стагнация'}
              </p>
            </div>
            <div className="bg-purple-50 rounded-lg p-3 text-center">
              <p className="text-sm text-gray-600">Всего оценок</p>
              <p className="text-2xl font-bold text-purple-600">{currentDomainData.scores.length}</p>
            </div>
          </div>

          <div className="mb-6">
            <h4 className="text-lg font-semibold text-gray-700 mb-3">Динамика развития</h4>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis domain={[0, 10]} />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="score" stroke="#3b82f6" strokeWidth={2} name="Балл" />
              </LineChart>
            </ResponsiveContainer>
          </div>

          <div>
            <h4 className="text-lg font-semibold text-gray-700 mb-3">Комментарии специалистов</h4>
            <div className="space-y-2 max-h-48 overflow-y-auto">
              {currentDomainData.comments.map((comment, idx) => (
                comment && (
                  <div key={idx} className="bg-gray-50 rounded-lg p-3">
                    <p className="text-sm text-gray-700">{comment}</p>
                    <p className="text-xs text-gray-400 mt-1">{currentDomainData.dates[idx]}</p>
                  </div>
                )
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
};

export default ChildProgressChart;

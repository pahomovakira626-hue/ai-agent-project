import React, { useState, useEffect } from 'react';

function App() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [backendOk, setBackendOk] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [showExercises, setShowExercises] = useState(false);

  // Проверка бэкенда при загрузке
  useEffect(() => {
    fetch('http://localhost:8000/health')
      .then(res => res.json())
      .then(() => setBackendOk(true))
      .catch(() => setBackendOk(false));
  }, []);

  // Функция входа
  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    
    const formData = new URLSearchParams();
    formData.append('username', username);
    formData.append('password', password);
    
    try {
      const res = await fetch('http://localhost:8000/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: formData
      });
      
      if (res.ok) {
        const data = await res.json();
        localStorage.setItem('token', data.access_token);
        setIsLoggedIn(true);
        setError('');
      } else {
        setError('Неверный логин или пароль');
      }
    } catch (err) {
      setError('Ошибка подключения к серверу');
    } finally {
      setLoading(false);
    }
  };

  // Выход
  const handleLogout = () => {
    localStorage.removeItem('token');
    setIsLoggedIn(false);
    setUsername('');
    setPassword('');
    setShowExercises(false);
  };

  // Если показать каталог упражнений
  if (showExercises) {
    const exercises = [
      { id: 1, name: '🏃‍♂️ Дорожка препятствий', category: 'Моторика', difficulty: 'Средний', desc: 'Развивает координацию и крупную моторику' },
      { id: 2, name: '🧩 Сортировка по цветам', category: 'Сенсорика', difficulty: 'Легкий', desc: 'Развивает внимание и сенсорное восприятие' },
      { id: 3, name: '🫧 Мыльные пузыри', category: 'Дыхательные', difficulty: 'Легкий', desc: 'Тренирует дыхание и оральную моторику' },
      { id: 4, name: '📖 PECS карточки', category: 'Коммуникация', difficulty: 'Средний', desc: 'Обучение выражению желаний через карточки' },
      { id: 5, name: '🪞 Имитация движений', category: 'Подражание', difficulty: 'Легкий', desc: 'Повторение простых движений за педагогом' },
      { id: 6, name: '🎵 Музыкальная пауза', category: 'Сенсорика', difficulty: 'Средний', desc: 'Реакция на остановку музыки' },
      { id: 7, name: '🖐️ Пальчиковая гимнастика', category: 'Мелкая моторика', difficulty: 'Легкий', desc: 'Развитие мелкой моторики рук' },
      { id: 8, name: '👀 Зрительный контакт', category: 'Социальные навыки', difficulty: 'Средний', desc: 'Установление и поддержание зрительного контакта' },
    ];
    
    return (
      <div style={{ fontFamily: 'Arial', maxWidth: '1200px', margin: '0 auto', padding: '20px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #ddd', paddingBottom: '10px', marginBottom: '20px' }}>
          <h1 style={{ color: '#2563eb' }}>🏋️ Каталог упражнений</h1>
          <div>
            {isLoggedIn && <span style={{ marginRight: '15px', color: '#666' }}>👤 {username}</span>}
            <button onClick={() => setShowExercises(false)} style={{ padding: '8px 16px', background: '#6b7280', color: 'white', border: 'none', borderRadius: '5px', cursor: 'pointer' }}>
              ← Назад
            </button>
          </div>
        </div>
        
        <p style={{ marginBottom: '20px', color: '#666' }}>Коррекционные и развивающие активности для детей с РАС/ОВЗ</p>
        
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))', gap: '20px' }}>
          {exercises.map(ex => (
            <div key={ex.id} style={{ border: '1px solid #e5e7eb', borderRadius: '12px', padding: '20px', background: 'white', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
              <h3 style={{ margin: '0 0 10px 0', fontSize: '18px' }}>{ex.name}</h3>
              <p style={{ color: '#666', margin: '5px 0', fontSize: '14px' }}>{ex.desc}</p>
              <div style={{ marginTop: '15px', display: 'flex', gap: '10px' }}>
                <span style={{ fontSize: '12px', background: '#e0e7ff', padding: '4px 8px', borderRadius: '20px', color: '#3730a3' }}>📂 {ex.category}</span>
                <span style={{ fontSize: '12px', background: ex.difficulty === 'Легкий' ? '#dcfce7' : ex.difficulty === 'Средний' ? '#fef3c7' : '#fee2e2', padding: '4px 8px', borderRadius: '20px', color: ex.difficulty === 'Легкий' ? '#166534' : ex.difficulty === 'Средний' ? '#92400e' : '#991b1b' }}>
                  ⭐ {ex.difficulty}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  // ГЛАВНАЯ СТРАНИЦА С ФОРМОЙ ВХОДА
  return (
    <div style={{ 
      minHeight: '100vh', 
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      display: 'flex',
      justifyContent: 'center',
      alignItems: 'center',
      fontFamily: 'Arial, sans-serif'
    }}>
      <div style={{ 
        background: 'white', 
        borderRadius: '20px', 
        padding: '40px', 
        width: '450px',
        maxWidth: '90%',
        boxShadow: '0 20px 60px rgba(0,0,0,0.3)'
      }}>
        <div style={{ textAlign: 'center', marginBottom: '30px' }}>
          <div style={{ fontSize: '48px' }}>🎯</div>
          <h1 style={{ color: '#333', marginBottom: '10px' }}>AI Agent</h1>
          <h2 style={{ color: '#667eea', fontSize: '18px', fontWeight: 'normal' }}>Центр помощи детям с РАС/ОВЗ</h2>
        </div>

        {/* Статус бэкенда */}
        <div style={{ 
          padding: '10px', 
          borderRadius: '10px', 
          backgroundColor: backendOk ? '#d4edda' : '#f8d7da',
          color: backendOk ? '#155724' : '#721c24',
          textAlign: 'center',
          marginBottom: '20px',
          fontSize: '14px'
        }}>
          {backendOk ? '✅ Бэкенд работает' : '❌ Бэкенд не доступен'}
        </div>

        {/* Форма входа - ТОЛЬКО КОГДА НЕ ЗАЛОГИНЕН */}
        {!isLoggedIn ? (
          <form onSubmit={handleLogin}>
            <div style={{ marginBottom: '15px' }}>
              <label style={{ display: 'block', marginBottom: '5px', color: '#555', fontWeight: 'bold' }}>👤 Имя пользователя</label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                style={{ 
                  width: '100%', 
                  padding: '12px', 
                  border: '1px solid #ddd', 
                  borderRadius: '8px', 
                  fontSize: '16px',
                  boxSizing: 'border-box'
                }}
                placeholder="Введите имя пользователя"
                required
              />
            </div>
            
            <div style={{ marginBottom: '20px' }}>
              <label style={{ display: 'block', marginBottom: '5px', color: '#555', fontWeight: 'bold' }}>🔒 Пароль</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                style={{ 
                  width: '100%', 
                  padding: '12px', 
                  border: '1px solid #ddd', 
                  borderRadius: '8px', 
                  fontSize: '16px',
                  boxSizing: 'border-box'
                }}
                placeholder="Введите пароль"
                required
              />
            </div>
            
            {error && (
              <div style={{ 
                padding: '10px', 
                backgroundColor: '#f8d7da', 
                color: '#721c24', 
                borderRadius: '8px', 
                marginBottom: '15px',
                fontSize: '14px',
                textAlign: 'center'
              }}>
                {error}
              </div>
            )}
            
            <button 
              type="submit" 
              disabled={loading}
              style={{ 
                width: '100%', 
                padding: '12px', 
                backgroundColor: '#667eea', 
                color: 'white', 
                border: 'none', 
                borderRadius: '8px', 
                fontSize: '16px', 
                fontWeight: 'bold',
                cursor: loading ? 'not-allowed' : 'pointer',
                opacity: loading ? 0.7 : 1
              }}
            >
              {loading ? 'Вход...' : '🔐 Войти'}
            </button>
            
            <div style={{ marginTop: '15px', textAlign: 'center', fontSize: '12px', color: '#999' }}>
              <p>Тестовые данные:</p>
              <p style={{ fontWeight: 'bold' }}>Логин: teacher1 | Пароль: 123456</p>
            </div>
          </form>
        ) : (
          // ДАШБОРД ПОСЛЕ ВХОДА
          <div>
            <div style={{ textAlign: 'center', marginBottom: '20px' }}>
              <div style={{ fontSize: '48px' }}>📊</div>
              <h3 style={{ color: '#333' }}>Добро пожаловать, {username}!</h3>
              <p style={{ color: '#666', fontSize: '14px' }}>Вы успешно вошли в систему</p>
            </div>
            
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginBottom: '20px' }}>
              <div style={{ background: '#eff6ff', padding: '15px', borderRadius: '10px', textAlign: 'center' }}>
                <div style={{ fontSize: '24px' }}>👶</div>
                <div style={{ fontSize: '20px', fontWeight: 'bold' }}>25</div>
                <div style={{ fontSize: '12px', color: '#666' }}>Детей</div>
              </div>
              <div style={{ background: '#ecfdf5', padding: '15px', borderRadius: '10px', textAlign: 'center' }}>
                <div style={{ fontSize: '24px' }}>📋</div>
                <div style={{ fontSize: '20px', fontWeight: 'bold' }}>102</div>
                <div style={{ fontSize: '12px', color: '#666' }}>Сессии</div>
              </div>
            </div>
            
            <div style={{ background: '#f3f4f6', padding: '15px', borderRadius: '10px', marginBottom: '20px' }}>
              <h4 style={{ margin: '0 0 10px 0', color: '#333' }}>📊 Средние баллы по доменам:</h4>
              <ul style={{ margin: 0, paddingLeft: '20px', color: '#555' }}>
                <li>🗣 Вербальные просьбы: 6.5</li>
                <li>👂 Слуховое восприятие: 5.2</li>
                <li>🤝 Социальные навыки: 2.7</li>
                <li>🖐 Моторная имитация: 2.7</li>
              </ul>
            </div>
            
            <button 
              onClick={() => setShowExercises(true)}
              style={{ 
                width: '100%', 
                padding: '12px', 
                backgroundColor: '#10b981', 
                color: 'white', 
                border: 'none', 
                borderRadius: '8px', 
                fontSize: '16px', 
                fontWeight: 'bold',
                cursor: 'pointer',
                marginBottom: '10px'
              }}
            >
              🏋️ Каталог упражнений
            </button>
            
            <button 
              onClick={handleLogout}
              style={{ 
                width: '100%', 
                padding: '12px', 
                backgroundColor: '#ef4444', 
                color: 'white', 
                border: 'none', 
                borderRadius: '8px', 
                fontSize: '16px', 
                cursor: 'pointer'
              }}
            >
              🚪 Выйти
            </button>
            
            <div style={{ marginTop: '15px', textAlign: 'center' }}>
              <a href="http://localhost:8000/docs" target="_blank" style={{ color: '#667eea', fontSize: '12px', textDecoration: 'none' }}>
                📚 API Документация
              </a>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;

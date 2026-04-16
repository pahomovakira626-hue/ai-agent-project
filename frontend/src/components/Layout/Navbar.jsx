import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';

const Navbar = () => {
  const navigate = useNavigate();
  const token = localStorage.getItem('access_token');
  const user = JSON.parse(localStorage.getItem('user') || '{}');

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    toast.success('Выход выполнен');
    navigate('/login');
  };

  return (
    <nav className="bg-white shadow-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <Link to="/" className="flex items-center space-x-2">
            <span className="text-2xl">🎯</span>
            <span className="font-bold text-xl text-gray-800">AI Agent РАС/ОВЗ</span>
          </Link>

          <div className="flex items-center space-x-4">
            {token ? (
              <>
                <Link to="/" className="text-gray-600 hover:text-blue-600">Дашборд</Link>
                <Link to="/exercises" className="text-gray-600 hover:text-blue-600">Упражнения</Link>
                <Link to="/tasks" className="text-gray-600 hover:text-blue-600">Задачи</Link>
                <div className="flex items-center space-x-3">
                  <span className="text-sm text-gray-500">👤 {user.username || 'Пользователь'}</span>
                  <button
                    onClick={handleLogout}
                    className="bg-red-500 text-white px-3 py-1 rounded-lg hover:bg-red-600 transition"
                  >
                    Выйти
                  </button>
                </div>
              </>
            ) : (
              <>
                <Link to="/login" className="text-gray-600 hover:text-blue-600">Вход</Link>
                <Link to="/register" className="bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600">
                  Регистрация
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;

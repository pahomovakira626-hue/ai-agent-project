import React, { useState, useEffect } from 'react';
import { tasksApi } from '../services/api';
import toast from 'react-hot-toast';

const DashboardPage = () => {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [newTask, setNewTask] = useState('');

  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      const response = await tasksApi.getAll();
      setTasks(response.data || []);
    } catch (error) {
      console.error('Failed to fetch tasks:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTask = async (e) => {
    e.preventDefault();
    if (!newTask.trim()) return;
    
    try {
      await tasksApi.create(newTask);
      toast.success('Задача создана!');
      setNewTask('');
      fetchTasks();
    } catch (error) {
      toast.error('Ошибка создания задачи');
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-gray-800 mb-2">📊 Дашборд</h1>
      <p className="text-gray-600 mb-6">Управление AI-агентом и отслеживание прогресса</p>

      <div className="bg-white rounded-lg shadow p-6 mb-8">
        <h2 className="text-xl font-semibold mb-4">➕ Создать новую задачу для AI</h2>
        <form onSubmit={handleCreateTask} className="flex gap-4">
          <input
            type="text"
            value={newTask}
            onChange={(e) => setNewTask(e.target.value)}
            placeholder="Опишите задачу для AI-агента..."
            className="flex-1 px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <button
            type="submit"
            className="bg-blue-500 text-white px-4 py-2 rounded-md hover:bg-blue-600 transition"
          >
            Создать
          </button>
        </form>
      </div>

      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold mb-4">📋 Последние задачи</h2>
        {loading ? (
          <p className="text-gray-500">Загрузка...</p>
        ) : tasks.length === 0 ? (
          <p className="text-gray-500">Нет задач. Создайте первую!</p>
        ) : (
          <div className="space-y-3">
            {tasks.slice(0, 10).map((task) => (
              <div key={task.id} className="border rounded-lg p-3 hover:bg-gray-50">
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <p className="text-gray-800">{task.input_text}</p>
                    <p className="text-xs text-gray-400 mt-1">
                      {new Date(task.created_at).toLocaleString()}
                    </p>
                  </div>
                  <span className={\px-2 py-1 rounded-full text-xs \\}>
                    {task.status === 'completed' ? '✅ Завершена' : task.status === 'processing' ? '⏳ В обработке' : '⏸ Ожидает'}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default DashboardPage;

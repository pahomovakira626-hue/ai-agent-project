import React, { useState, useEffect } from 'react';
import { exercisesApi } from '../services/exercises';
import toast from 'react-hot-toast';

const ExercisesPage = () => {
  const [exercises, setExercises] = useState([]);
  const [filteredExercises, setFilteredExercises] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [selectedExercise, setSelectedExercise] = useState(null);

  useEffect(() => {
    fetchCategories();
    fetchExercises();
  }, []);

  useEffect(() => {
    filterExercises();
  }, [exercises, searchTerm, selectedCategory]);

  const fetchCategories = async () => {
    try {
      const data = await exercisesApi.getCategories();
      setCategories(data.results || []);
    } catch (err) {
      console.error('Failed to fetch categories:', err);
    }
  };

  const fetchExercises = async () => {
    setLoading(true);
    try {
      const data = await exercisesApi.getAll({ limit: 50 });
      setExercises(data.results || []);
      setFilteredExercises(data.results || []);
    } catch (err) {
      toast.error('Не удалось загрузить упражнения');
    } finally {
      setLoading(false);
    }
  };

  const filterExercises = () => {
    let filtered = [...exercises];
    if (searchTerm) {
      filtered = filtered.filter(ex =>
        ex.name?.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }
    if (selectedCategory) {
      filtered = filtered.filter(ex => 
        ex.category?.id === parseInt(selectedCategory)
      );
    }
    setFilteredExercises(filtered);
  };

  const getDifficulty = (exercise) => {
    const desc = (exercise.description || '').toLowerCase();
    if (desc.includes('beginner')) return { level: 'Легкий', color: 'green' };
    if (desc.includes('intermediate')) return { level: 'Средний', color: 'orange' };
    return { level: 'Сложный', color: 'red' };
  };

  if (loading) {
    return <div className="flex justify-center items-center h-64 text-gray-500">Загрузка упражнений...</div>;
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-gray-800 mb-2">🏋️ Каталог упражнений</h1>
      <p className="text-gray-600 mb-6">Коррекционные и развивающие активности для детей с РАС/ОВЗ</p>

      <div className="bg-white rounded-lg shadow p-4 mb-6">
        <div className="grid md:grid-cols-2 gap-4">
          <input
            type="text"
            placeholder="Поиск по названию..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            className="px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">Все категории</option>
            {categories.map(cat => (
              <option key={cat.id} value={cat.id}>{cat.name}</option>
            ))}
          </select>
        </div>
        {(searchTerm || selectedCategory) && (
          <button
            onClick={() => { setSearchTerm(''); setSelectedCategory(''); }}
            className="mt-3 text-sm text-blue-600 hover:text-blue-800"
          >
            Сбросить фильтры
          </button>
        )}
      </div>

      {filteredExercises.length === 0 ? (
        <div className="text-center py-12"><p className="text-gray-500">Ничего не найдено</p></div>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredExercises.map(ex => {
            const difficulty = getDifficulty(ex);
            return (
              <div
                key={ex.id}
                onClick={() => setSelectedExercise(ex)}
                className="bg-white rounded-xl shadow-md overflow-hidden hover:shadow-lg transition-shadow cursor-pointer"
              >
                <div className="h-32 bg-gradient-to-r from-blue-400 to-purple-500 flex items-center justify-center">
                  <span className="text-4xl">🏃</span>
                </div>
                <div className="p-4">
                  <h3 className="font-bold text-lg mb-2 truncate">{ex.name || 'Без названия'}</h3>
                  <p className="text-gray-600 text-sm line-clamp-2">{ex.description?.substring(0, 100) || 'Описание отсутствует'}</p>
                  <div className="mt-3 flex justify-between items-center">
                    <span className="text-xs text-gray-500">{ex.category?.name}</span>
                    <span className={\	ext-xs px-2 py-1 rounded-full bg-\-100 text-\-800\}>{difficulty.level}</span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {selectedExercise && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl max-w-2xl w-full max-h-[80vh] overflow-y-auto">
            <div className="sticky top-0 bg-white border-b p-4 flex justify-between items-center">
              <h2 className="text-xl font-bold">{selectedExercise.name}</h2>
              <button onClick={() => setSelectedExercise(null)} className="text-gray-500 hover:text-gray-700 text-2xl">×</button>
            </div>
            <div className="p-6">
              <p className="text-gray-700 mb-4">{selectedExercise.description}</p>
              <div className="bg-gray-50 rounded-lg p-4">
                <h3 className="font-semibold mb-2">📋 Рекомендации для педагога:</h3>
                <ul className="list-disc list-inside text-gray-600 space-y-1">
                  <li>Используйте визуальную поддержку (карточки, жесты)</li>
                  <li>Начинайте с простых вариантов, постепенно усложняя</li>
                  <li>Хвалите за каждую попытку выполнения</li>
                  <li>При сопротивлении — сделайте перерыв</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ExercisesPage;

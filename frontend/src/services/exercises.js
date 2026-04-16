const WGER_API = 'https://wger.de/api/v2';

export const exercisesApi = {
  getAll: async (params = {}) => {
    const searchParams = new URLSearchParams({ limit: 50, ...params });
    const response = await fetch(${WGER_API}/exercise/?);
    if (!response.ok) throw new Error('Failed to fetch exercises');
    return response.json();
  },
  
  getCategories: async () => {
    const response = await fetch(${WGER_API}/exercisecategory/);
    if (!response.ok) throw new Error('Failed to fetch categories');
    return response.json();
  },
  
  getById: async (id) => {
    const response = await fetch(${WGER_API}/exercise/);
    if (!response.ok) throw new Error('Failed to fetch exercise');
    return response.json();
  },
};

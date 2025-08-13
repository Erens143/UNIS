const API_BASE_URL = 'http://localhost:8000/api/v1';

export const forecastingService = {
  // Lấy danh sách sản phẩm
  async getProducts() {
    try {
      const response = await fetch(`${API_BASE_URL}/forecasting/products`);
      if (!response.ok) {
        throw new Error('Failed to fetch products');
      }
      const data = await response.json();
      return data.products || [];
    } catch (error) {
      console.error('Error fetching products:', error);
      throw error;
    }
  },

  // Lấy danh sách mô hình
  async getModels() {
    try {
      const response = await fetch(`${API_BASE_URL}/forecasting/models`);
      if (!response.ok) {
        throw new Error('Failed to fetch models');
      }
      const data = await response.json();
      return data.models || [];
    } catch (error) {
      console.error('Error fetching models:', error);
      throw error;
    }
  },

  // Tạo dự báo
  async createForecast(forecastRequest) {
    try {
      const response = await fetch(`${API_BASE_URL}/forecasting/forecast`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(forecastRequest),
      });
      
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to create forecast');
      }
      
      return await response.json();
    } catch (error) {
      console.error('Error creating forecast:', error);
      throw error;
    }
  },

  // Lấy lịch sử dự báo
  async getForecastHistory(productId) {
    try {
      const response = await fetch(`${API_BASE_URL}/forecasting/history/${productId}`);
      if (!response.ok) {
        throw new Error('Failed to fetch forecast history');
      }
      const data = await response.json();
      return data.history || [];
    } catch (error) {
      console.error('Error fetching forecast history:', error);
      throw error;
    }
  },

  // Lấy dữ liệu lịch sử thực tế
  async getHistoricalData(productId) {
    try {
      const response = await fetch(`${API_BASE_URL}/forecasting/historical-data/${productId}`);
      if (!response.ok) {
        throw new Error('Failed to fetch historical data');
      }
      const data = await response.json();
      return data.historical_data || [];
    } catch (error) {
      console.error('Error fetching historical data:', error);
      throw error;
    }
  },

  // Huấn luyện mô hình mới
  async trainModel(trainingRequest) {
    try {
      const response = await fetch(`${API_BASE_URL}/forecasting/train`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(trainingRequest),
      });
      
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to train model');
      }
      
      return await response.json();
    } catch (error) {
      console.error('Error training model:', error);
      throw error;
    }
  }
};

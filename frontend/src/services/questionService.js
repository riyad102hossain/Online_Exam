import api from './api';

class QuestionService {
  async getQuestions(params = {}) {
    const response = await api.get('/questions', { params });
    return response.data;
  }

  async getQuestion(id) {
    const response = await api.get(`/questions/${id}`);
    return response.data;
  }

  async createQuestion(questionData) {
    const response = await api.post('/questions', questionData);
    return response.data;
  }

  async updateQuestion(id, questionData) {
    const response = await api.put(`/questions/${id}`, questionData);
    return response.data;
  }

  async deleteQuestion(id) {
    await api.delete(`/questions/${id}`);
  }

  async importExcelPreview(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post('/questions/import-excel', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  }

  async importExcelConfirm(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post('/questions/import-excel/confirm', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  }
}

export default new QuestionService();


import api from './api';

class ExamService {
  // Admin endpoints
  async getExams(params = {}) {
    const response = await api.get('/exams', { params });
    return response.data;
  }

  async getExam(id) {
    const response = await api.get(`/exams/${id}`);
    return response.data;
  }

  async createExam(examData) {
    const response = await api.post('/exams', examData);
    return response.data;
  }

  async updateExam(id, examData) {
    const response = await api.put(`/exams/${id}`, examData);
    return response.data;
  }

  async deleteExam(id) {
    await api.delete(`/exams/${id}`);
  }

  async addQuestionToExam(examId, questionData) {
    const response = await api.post(`/exams/${examId}/questions`, questionData);
    return response.data;
  }

  async removeQuestionFromExam(examId, questionId) {
    await api.delete(`/exams/${examId}/questions/${questionId}`);
  }

  async publishExam(examId) {
    const response = await api.patch(`/exams/${examId}/publish`);
    return response.data;
  }

  async unpublishExam(examId) {
    const response = await api.patch(`/exams/${examId}/unpublish`);
    return response.data;
  }

  // Student endpoints
  async getAvailableExams(params = {}) {
    const response = await api.get('/student/exams/available', { params });
    return response.data;
  }

  async getStudentExamDetails(examId) {
    const response = await api.get(`/student/exams/${examId}`);
    return response.data;
  }

  async startExam(examId) {
    const response = await api.post(`/student/exams/${examId}/start`);
    return response.data;
  }

  async getExamAttempt(attemptId) {
    const response = await api.get(`/student/exams/attempts/${attemptId}`);
    return response.data;
  }

  async submitExam(attemptId) {
    const response = await api.post(`/student/exams/attempts/${attemptId}/submit`);
    return response.data;
  }
}

export default new ExamService();


import api from './api';

class ResultService {
  async getExamResult(attemptId) {
    const response = await api.get(`/results/attempts/${attemptId}`);
    return response.data;
  }

  async getExamAnswers(attemptId) {
    const response = await api.get(`/results/attempts/${attemptId}/answers`);
    return response.data;
  }

  async getAllExamResults(examId) {
    const response = await api.get(`/results/exams/${examId}`);
    return response.data;
  }

  async gradeAnswer(answerId, gradeData) {
    const response = await api.patch(`/results/answers/${answerId}/grade`, gradeData);
    return response.data;
  }
}

export default new ResultService();


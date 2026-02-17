import api from './api';

class AnswerService {
  async saveAnswer(attemptId, questionId, answerValue) {
    const response = await api.put(
      `/answers/attempts/${attemptId}/questions/${questionId}`,
      { answer_value: answerValue }
    );
    return response.data;
  }

  async getAttemptAnswers(attemptId) {
    const response = await api.get(`/answers/attempts/${attemptId}`);
    return response.data;
  }
}

export default new AnswerService();


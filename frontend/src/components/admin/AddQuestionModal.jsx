import { useState, useEffect, useCallback } from 'react';
import Button from '../common/Button';
import Input from '../common/Input';
import questionService from '../../services/questionService';
import examService from '../../services/examService';
import { getQuestionTypeLabel } from '../../utils/formatters';

const AddQuestionModal = ({ examId, existingQuestions, onSuccess, onCancel }) => {
  const [questions, setQuestions] = useState([]);
  const [selectedQuestion, setSelectedQuestion] = useState('');
  const [selectedQuestionData, setSelectedQuestionData] = useState(null);
  const [order, setOrder] = useState(existingQuestions.length + 1);
  const [score, setScore] = useState(1);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const fetchQuestions = useCallback(async () => {
    try {
      const params = {
        page: 1,
        page_size: 100, // Increased to show more questions
        ...(search && { search }),
      };
      const response = await questionService.getQuestions(params);
      
      // Filter out already added questions
      const existingIds = existingQuestions.map(eq => eq.question_id);
      const filtered = response.items.filter(q => !existingIds.includes(q.id));
      
      setQuestions(filtered);
    } catch (error) {
      console.error('Failed to fetch questions:', error);
    }
  }, [search, existingQuestions]);

  useEffect(() => {
    fetchQuestions();
  }, [search, fetchQuestions]);
  
  // Auto-fill score when question is selected
  const handleQuestionChange = (e) => {
    const questionId = e.target.value;
    setSelectedQuestion(questionId);
    
    if (questionId) {
      const question = questions.find(q => q.id === questionId);
      if (question) {
        setSelectedQuestionData(question);
        setScore(question.max_score || 1); // Auto-fill with question's max_score
      }
    } else {
      setSelectedQuestionData(null);
      setScore(1);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!selectedQuestion) {
      setError('Please select a question');
      return;
    }

    setLoading(true);
    setError('');

    try {
      await examService.addQuestionToExam(examId, {
        question_id: selectedQuestion,
        order: parseInt(order),
        question_score: parseInt(score),
      });
      
      onSuccess();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to add question to exam');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg">
          {error}
        </div>
      )}

      <Input
        label="Search Questions"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        placeholder="Search by title or description..."
        className="mb-4"
      />

      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Select Question <span className="text-red-500">*</span>
        </label>
        <select
          value={selectedQuestion}
          onChange={handleQuestionChange}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 max-h-48 overflow-y-auto"
          required
          size="8"
        >
          <option value="">-- Select a question --</option>
          {questions.map((question) => (
            <option key={question.id} value={question.id}>
              [{getQuestionTypeLabel(question.type)}] {question.title}
            </option>
          ))}
        </select>
        {questions.length === 0 && (
          <p className="mt-2 text-sm text-gray-500">
            {search ? 'No matching questions found' : 'No available questions'}
          </p>
        )}
      </div>

      {selectedQuestionData && (
        <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
          <p className="text-sm text-blue-800">
            <strong>Question Max Score:</strong> {selectedQuestionData.max_score} points
          </p>
        </div>
      )}

      <div className="grid grid-cols-2 gap-4">
        <Input
          label="Order"
          type="number"
          value={order}
          onChange={(e) => setOrder(e.target.value)}
          required
          min="1"
        />

        <Input
          label={`Score${selectedQuestionData ? ' (from question)' : ''}`}
          type="number"
          value={score}
          onChange={(e) => setScore(e.target.value)}
          required
          min="1"
          max={selectedQuestionData ? selectedQuestionData.max_score : undefined}
        />
      </div>
      
      {selectedQuestionData && score > selectedQuestionData.max_score && (
        <p className="text-sm text-yellow-600 mt-2">
          ⚠️ Score is higher than question's max score ({selectedQuestionData.max_score})
        </p>
      )}

      <div className="flex justify-end gap-2 mt-6">
        <Button variant="outline" type="button" onClick={onCancel}>
          Cancel
        </Button>
        <Button type="submit" disabled={loading || !selectedQuestion}>
          {loading ? 'Adding...' : 'Add Question'}
        </Button>
      </div>
    </form>
  );
};

export default AddQuestionModal;


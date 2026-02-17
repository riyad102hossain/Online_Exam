import { useState } from 'react';
import Button from '../common/Button';
import Input from '../common/Input';
import resultService from '../../services/resultService';

const ManualGradeForm = ({ answer, onSuccess, onCancel }) => {
  const question = answer.question || {};
  const maxScore = question.question_score || question.max_score || 10;
  
  const [formData, setFormData] = useState({
    score: answer.score || 0,
    is_correct: answer.is_correct || false,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData({
      ...formData,
      [name]: type === 'checkbox' ? checked : value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      await resultService.gradeAnswer(answer.id, {
        score: parseInt(formData.score),
        is_correct: formData.is_correct,
      });
      onSuccess();
    } catch (err) {
      console.error('Grading error:', err);
      console.error('Error response:', err.response);
      const errorMessage = err.response?.data?.detail || err.message || 'Failed to grade answer';
      setError(errorMessage);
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

      {/* Question Info */}
      {question.title && (
        <div className="mb-4 p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <p className="text-sm font-medium text-blue-900 mb-1">Question:</p>
          <p className="text-gray-900">{question.title}</p>
          <p className="text-xs text-blue-700 mt-2">
            Maximum Score: {maxScore} points
          </p>
        </div>
      )}

      {/* Display Answer */}
      <div className="mb-4 p-4 bg-gray-50 rounded-lg">
        <p className="text-sm font-medium text-gray-700 mb-2">Student Answer:</p>
        <div className="text-gray-900">
          {Array.isArray(answer.answer_value) ? (
            <ul className="list-disc list-inside">
              {answer.answer_value.map((val, i) => (
                <li key={i}>{val}</li>
              ))}
            </ul>
          ) : typeof answer.answer_value === 'object' ? (
            <pre className="text-sm">{JSON.stringify(answer.answer_value, null, 2)}</pre>
          ) : (
            <p className="whitespace-pre-wrap">{answer.answer_value || '(No answer provided)'}</p>
          )}
        </div>
      </div>

      <Input
        label={`Score (0 - ${maxScore})`}
        type="number"
        name="score"
        value={formData.score}
        onChange={handleChange}
        required
        min="0"
        max={maxScore}
      />

      <div className="mb-4">
        <label className="flex items-center">
          <input
            type="checkbox"
            name="is_correct"
            checked={formData.is_correct}
            onChange={handleChange}
            className="h-4 w-4 text-blue-600 rounded focus:ring-blue-500"
          />
          <span className="ml-2 text-sm font-medium text-gray-700">
            Mark as Correct
          </span>
        </label>
      </div>

      <div className="flex justify-end gap-2 mt-6">
        <Button variant="outline" type="button" onClick={onCancel}>
          Cancel
        </Button>
        <Button type="submit" disabled={loading}>
          {loading ? 'Saving...' : 'Save Grade'}
        </Button>
      </div>
    </form>
  );
};

export default ManualGradeForm;


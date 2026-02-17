import { useState, useEffect } from 'react';
import Button from '../common/Button';
import Input from '../common/Input';
import questionService from '../../services/questionService';

const QuestionForm = ({ question, onSuccess, onCancel }) => {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    complexity: '',
    type: 'SINGLE_CHOICE',
    options: [],
    correct_answers: '',
    max_score: 1,
    tags: [],
  });
  const [optionsText, setOptionsText] = useState('');
  const [tagsText, setTagsText] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (question) {
      setFormData({
        title: question.title || '',
        description: question.description || '',
        complexity: question.complexity || '',
        type: question.type || 'SINGLE_CHOICE',
        options: question.options || [],
        correct_answers: Array.isArray(question.correct_answers) 
          ? question.correct_answers.join(', ') 
          : question.correct_answers || '',
        max_score: question.max_score || 1,
        tags: question.tags || [],
      });
      setOptionsText(question.options ? question.options.join('\n') : '');
      setTagsText(question.tags ? question.tags.join(', ') : '');
    }
  }, [question]);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      // Parse options and tags
      const options = optionsText
        .split('\n')
        .map(o => o.trim())
        .filter(o => o);
      
      const tags = tagsText
        .split(',')
        .map(t => t.trim())
        .filter(t => t);

      // Prepare correct answers based on type
      let correctAnswers = formData.correct_answers;
      if (formData.type === 'MULTI_CHOICE') {
        correctAnswers = formData.correct_answers
          .split(',')
          .map(a => a.trim())
          .filter(a => a);
      }

      const submitData = {
        ...formData,
        options: ['SINGLE_CHOICE', 'MULTI_CHOICE'].includes(formData.type) ? options : null,
        correct_answers: ['SINGLE_CHOICE', 'MULTI_CHOICE', 'TEXT'].includes(formData.type) 
          ? correctAnswers 
          : null,
        tags: tags.length > 0 ? tags : null,
      };

      if (question) {
        await questionService.updateQuestion(question.id, submitData);
      } else {
        await questionService.createQuestion(submitData);
      }
      
      onSuccess();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save question');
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
        label="Title"
        name="title"
        value={formData.title}
        onChange={handleChange}
        required
        placeholder="Enter question title"
      />

      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Description
        </label>
        <textarea
          name="description"
          value={formData.description}
          onChange={handleChange}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
          rows="3"
          placeholder="Enter question description"
        />
      </div>

      <div className="grid grid-cols-2 gap-4">
        <Input
          label="Complexity"
          name="complexity"
          value={formData.complexity}
          onChange={handleChange}
          required
          placeholder="e.g., Easy, Medium, Hard"
        />

        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Type <span className="text-red-500">*</span>
          </label>
          <select
            name="type"
            value={formData.type}
            onChange={handleChange}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            required
          >
            <option value="SINGLE_CHOICE">Single Choice</option>
            <option value="MULTI_CHOICE">Multiple Choice</option>
            <option value="TEXT">Text</option>
            <option value="IMAGE_UPLOAD">Image Upload</option>
          </select>
        </div>
      </div>

      {['SINGLE_CHOICE', 'MULTI_CHOICE'].includes(formData.type) && (
        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Options (one per line) <span className="text-red-500">*</span>
          </label>
          <textarea
            value={optionsText}
            onChange={(e) => setOptionsText(e.target.value)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            rows="4"
            placeholder="Option 1&#10;Option 2&#10;Option 3"
            required
          />
        </div>
      )}

      {['SINGLE_CHOICE', 'MULTI_CHOICE', 'TEXT'].includes(formData.type) && (
        <Input
          label="Correct Answer(s)"
          name="correct_answers"
          value={formData.correct_answers}
          onChange={handleChange}
          placeholder={
            formData.type === 'MULTI_CHOICE'
              ? 'Enter correct answers separated by comma'
              : 'Enter correct answer'
          }
        />
      )}

      <Input
        label="Maximum Score"
        type="number"
        name="max_score"
        value={formData.max_score}
        onChange={handleChange}
        required
        min="1"
      />

      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Tags (comma separated)
        </label>
        <input
          type="text"
          value={tagsText}
          onChange={(e) => setTagsText(e.target.value)}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
          placeholder="python, algorithms, easy"
        />
      </div>

      <div className="flex justify-end gap-2 mt-6">
        <Button variant="outline" type="button" onClick={onCancel}>
          Cancel
        </Button>
        <Button type="submit" disabled={loading}>
          {loading ? 'Saving...' : question ? 'Update' : 'Create'}
        </Button>
      </div>
    </form>
  );
};

export default QuestionForm;


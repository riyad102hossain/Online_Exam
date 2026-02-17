import { getQuestionTypeLabel } from '../../utils/formatters';

const QuestionDisplay = ({ question, answer, onAnswerChange, questionNumber }) => {
  const handleSingleChoiceChange = (option) => {
    onAnswerChange(option);
  };

  const handleMultiChoiceChange = (option) => {
    const currentAnswers = Array.isArray(answer) ? answer : [];
    const newAnswers = currentAnswers.includes(option)
      ? currentAnswers.filter((a) => a !== option)
      : [...currentAnswers, option];
    onAnswerChange(newAnswers);
  };

  const handleTextChange = (e) => {
    onAnswerChange(e.target.value);
  };

  const handleImageChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      // In a real application, you would upload the file to a server
      // For now, we'll just store the file name
      onAnswerChange({ file_name: file.name, file_size: file.size });
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <span className="px-3 py-1 bg-blue-600 text-white font-medium rounded">
            Q{questionNumber}
          </span>
          <span className="px-2 py-1 text-xs font-medium rounded bg-gray-100 text-gray-800">
            {getQuestionTypeLabel(question.type)}
          </span>
        </div>
        <span className="px-3 py-1 bg-green-100 text-green-800 font-semibold rounded-lg">
          {question.question_score || question.max_score || 1} {(question.question_score || question.max_score || 1) === 1 ? 'mark' : 'marks'}
        </span>
      </div>

      <h2 className="text-xl font-semibold text-gray-900 mb-4">{question.title}</h2>

      {question.description && (
        <p className="text-gray-600 mb-6">{question.description}</p>
      )}

      <div className="space-y-3">
        {question.type === 'SINGLE_CHOICE' && question.options && (
          <div className="space-y-2">
            {question.options.map((option, index) => (
              <label
                key={index}
                className={`flex items-center p-4 border-2 rounded-lg cursor-pointer transition-colors ${
                  answer === option
                    ? 'border-blue-600 bg-blue-50'
                    : 'border-gray-200 hover:border-blue-300'
                }`}
              >
                <input
                  type="radio"
                  name={`question-${question.id}`}
                  value={option}
                  checked={answer === option}
                  onChange={() => handleSingleChoiceChange(option)}
                  className="h-4 w-4 text-blue-600 focus:ring-blue-500"
                />
                <span className="ml-3 text-gray-900">{option}</span>
              </label>
            ))}
          </div>
        )}

        {question.type === 'MULTI_CHOICE' && question.options && (
          <div className="space-y-2">
            {question.options.map((option, index) => {
              const isChecked = Array.isArray(answer) && answer.includes(option);
              return (
                <label
                  key={index}
                  className={`flex items-center p-4 border-2 rounded-lg cursor-pointer transition-colors ${
                    isChecked
                      ? 'border-blue-600 bg-blue-50'
                      : 'border-gray-200 hover:border-blue-300'
                  }`}
                >
                  <input
                    type="checkbox"
                    value={option}
                    checked={isChecked}
                    onChange={() => handleMultiChoiceChange(option)}
                    className="h-4 w-4 text-blue-600 rounded focus:ring-blue-500"
                  />
                  <span className="ml-3 text-gray-900">{option}</span>
                </label>
              );
            })}
          </div>
        )}

        {question.type === 'TEXT' && (
          <textarea
            value={answer || ''}
            onChange={handleTextChange}
            className="w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-blue-600 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 transition-colors"
            rows="6"
            placeholder="Type your answer here..."
          />
        )}

        {question.type === 'IMAGE_UPLOAD' && (
          <div>
            <input
              type="file"
              accept="image/*"
              onChange={handleImageChange}
              className="w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
            />
            {answer && answer.file_name && (
              <p className="mt-2 text-sm text-gray-600">
                Selected: {answer.file_name} ({Math.round(answer.file_size / 1024)} KB)
              </p>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default QuestionDisplay;


import { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Clock, AlertCircle, CheckCircle } from 'lucide-react';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import Modal from '../../components/common/Modal';
import examService from '../../services/examService';
import answerService from '../../services/answerService';
import { formatSeconds } from '../../utils/formatters';
import QuestionDisplay from '../../components/student/QuestionDisplay';

const TakeExam = () => {
  const { examId } = useParams();
  const navigate = useNavigate();
  const [attempt, setAttempt] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [answers, setAnswers] = useState({});
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [timeRemaining, setTimeRemaining] = useState(0);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [isSubmitModalOpen, setIsSubmitModalOpen] = useState(false);

  const handleAutoSubmit = useCallback(async () => {
    if (attempt) {
      try {
        await examService.submitExam(attempt.id);
        alert('Time is up! Your exam has been automatically submitted.');
        navigate('/student/results');
      } catch (error) {
        console.error('Failed to auto-submit exam:', error);
      }
    }
  }, [attempt, navigate]);

  const startOrResumeExam = useCallback(async () => {
    try {
      setLoading(true);
      const response = await examService.startExam(examId);
      setAttempt(response);
      setQuestions(response.questions);
      setTimeRemaining(response.time_remaining || response.exam.duration * 60);

      // Fetch existing answers
      const existingAnswers = await answerService.getAttemptAnswers(response.id);
      const answersMap = {};
      existingAnswers.forEach((answer) => {
        answersMap[answer.question_id] = answer.answer_value;
      });
      setAnswers(answersMap);
    } catch (error) {
      console.error('Failed to start exam:', error);
      alert(error.response?.data?.detail || 'Failed to start exam');
      navigate('/student');
    } finally {
      setLoading(false);
    }
  }, [examId, navigate]);

  useEffect(() => {
    startOrResumeExam();
  }, [startOrResumeExam]);

  useEffect(() => {
    if (timeRemaining > 0) {
      const timer = setInterval(() => {
        setTimeRemaining((prev) => {
          if (prev <= 1) {
            handleAutoSubmit();
            return 0;
          }
          return prev - 1;
        });
      }, 1000);

      return () => clearInterval(timer);
    }
  }, [timeRemaining, handleAutoSubmit]);

  const handleAnswerChange = useCallback(async (questionId, value) => {
    setAnswers((prev) => ({
      ...prev,
      [questionId]: value,
    }));

    // Auto-save answer
    if (attempt) {
      try {
        setSaving(true);
        await answerService.saveAnswer(attempt.id, questionId, value);
      } catch (error) {
        console.error('Failed to save answer:', error);
      } finally {
        setSaving(false);
      }
    }
  }, [attempt]);

  const handleNextQuestion = () => {
    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
    }
  };

  const handlePreviousQuestion = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex(currentQuestionIndex - 1);
    }
  };

  const handleQuestionNav = (index) => {
    setCurrentQuestionIndex(index);
  };

  const handleSubmitClick = () => {
    setIsSubmitModalOpen(true);
  };

  const handleSubmit = async () => {
    try {
      const result = await examService.submitExam(attempt.id);
      navigate('/student/results', {
        state: { 
          attemptId: attempt.id,
          result: result,
          examTitle: attempt.exam.title
        }
      });
    } catch (error) {
      console.error('Failed to submit exam:', error);
      alert(error.response?.data?.detail || 'Failed to submit exam');
    }
  };

  if (loading) {
    return <Loading message="Loading exam..." />;
  }

  if (!attempt || questions.length === 0) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <Card>
          <p className="text-gray-500">Exam not available</p>
        </Card>
      </div>
    );
  }

  const currentQuestion = questions[currentQuestionIndex];
  const answeredCount = Object.keys(answers).filter(qId => answers[qId] !== null && answers[qId] !== '').length;
  const isLastQuestion = currentQuestionIndex === questions.length - 1;

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="bg-white rounded-lg shadow-md p-4 mb-6">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{attempt.exam.title}</h1>
              <p className="text-sm text-gray-600 mt-1">
                Question {currentQuestionIndex + 1} of {questions.length} | 
                Answered: {answeredCount}/{questions.length}
              </p>
            </div>
            <div className="flex items-center gap-4">
              {saving && (
                <span className="text-sm text-blue-600">Saving...</span>
              )}
              <div className={`flex items-center gap-2 px-4 py-2 rounded-lg ${
                timeRemaining < 300 ? 'bg-red-100 text-red-800' : 'bg-blue-100 text-blue-800'
              }`}>
                <Clock className="h-5 w-5" />
                <span className="font-mono text-lg font-bold">
                  {formatSeconds(timeRemaining)}
                </span>
              </div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Question Navigation */}
          <div className="lg:col-span-1">
            <Card title="Questions">
              <div className="grid grid-cols-4 lg:grid-cols-3 gap-2">
                {questions.map((q, index) => {
                  const isAnswered = answers[q.id] !== null && answers[q.id] !== undefined && answers[q.id] !== '';
                  const isCurrent = index === currentQuestionIndex;
                  
                  return (
                    <button
                      key={q.id}
                      onClick={() => handleQuestionNav(index)}
                      className={`p-2 rounded-lg font-medium transition-colors ${
                        isCurrent
                          ? 'bg-blue-600 text-white'
                          : isAnswered
                          ? 'bg-green-100 text-green-800 hover:bg-green-200'
                          : 'bg-gray-100 text-gray-800 hover:bg-gray-200'
                      }`}
                    >
                      {index + 1}
                    </button>
                  );
                })}
              </div>
            </Card>
          </div>

          {/* Question Content */}
          <div className="lg:col-span-3">
            <Card>
              <QuestionDisplay
                question={currentQuestion}
                answer={answers[currentQuestion.id]}
                onAnswerChange={(value) => handleAnswerChange(currentQuestion.id, value)}
                questionNumber={currentQuestionIndex + 1}
              />

              {/* Navigation Buttons */}
              <div className="flex justify-between items-center mt-8 pt-6 border-t border-gray-200">
                <Button
                  variant="outline"
                  onClick={handlePreviousQuestion}
                  disabled={currentQuestionIndex === 0}
                >
                  Previous
                </Button>

                <div className="flex gap-2">
                  {isLastQuestion ? (
                    <Button
                      variant="success"
                      onClick={handleSubmitClick}
                      className="flex items-center gap-2"
                    >
                      <CheckCircle className="h-5 w-5" />
                      Submit Exam
                    </Button>
                  ) : (
                    <Button onClick={handleNextQuestion}>
                      Next
                    </Button>
                  )}
                </div>
              </div>
            </Card>
          </div>
        </div>

        {/* Submit Confirmation Modal */}
        <Modal
          isOpen={isSubmitModalOpen}
          onClose={() => setIsSubmitModalOpen(false)}
          title="Submit Exam"
        >
          <div className="space-y-4">
            <div className="flex items-start gap-3 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
              <AlertCircle className="h-6 w-6 text-yellow-600 flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-medium text-yellow-900">Are you sure you want to submit?</p>
                <p className="text-sm text-yellow-700 mt-1">
                  You have answered {answeredCount} out of {questions.length} questions.
                  Once submitted, you cannot make any changes.
                </p>
              </div>
            </div>

            <div className="flex justify-end gap-2">
              <Button variant="outline" onClick={() => setIsSubmitModalOpen(false)}>
                Cancel
              </Button>
              <Button variant="success" onClick={handleSubmit}>
                Yes, Submit
              </Button>
            </div>
          </div>
        </Modal>
      </div>
    </div>
  );
};

export default TakeExam;


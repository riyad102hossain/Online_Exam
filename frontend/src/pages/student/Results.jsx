import { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { CheckCircle, Award, Clock, Calendar, X } from 'lucide-react';
import Navbar from '../../components/common/Navbar';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import resultService from '../../services/resultService';
import { formatDateTime } from '../../utils/formatters';

const Results = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { attemptId, result: submissionResult, examTitle } = location.state || {};
  
  const [result, setResult] = useState(null);
  const [answers, setAnswers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (attemptId) {
      fetchResultDetails();
    } else {
      setLoading(false);
    }
  }, [attemptId]);

  const fetchResultDetails = async () => {
    try {
      const [resultData, answersData] = await Promise.all([
        resultService.getExamResult(attemptId),
        resultService.getExamAnswers(attemptId),
      ]);
      setResult(resultData);
      setAnswers(answersData);
    } catch (error) {
      console.error('Failed to fetch result details:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <Loading message="Loading your results..." />;
  }

  const totalScore = result?.total_score || submissionResult?.total_score || 0;
  const answeredCount = answers.length;
  const correctCount = answers.filter(a => a.is_correct === true).length;
  
  // Calculate total possible score from exam questions
  const totalPossibleScore = result?.exam?.exam_questions?.reduce(
    (sum, eq) => sum + (eq.question_score || 0), 
    0
  ) || 0;

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Success Message */}
        <Card className="mb-6">
          <div className="text-center py-8">
            <CheckCircle className="h-16 w-16 text-green-600 mx-auto mb-4" />
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              Exam Submitted Successfully!
            </h1>
            <p className="text-gray-600">
              {examTitle || result?.exam?.title || 'Your exam'} has been submitted and graded.
            </p>
          </div>
        </Card>

        {/* Score Card */}
        <Card className="mb-6">
          <div className="text-center py-8">
            <div className="inline-flex items-center justify-center w-24 h-24 bg-blue-100 rounded-full mb-4">
              <Award className="h-12 w-12 text-blue-600" />
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">Your Score</h2>
            <div className="text-6xl font-bold text-blue-600 mb-4">
              {totalScore}
              {totalPossibleScore > 0 && (
                <span className="text-3xl text-gray-400"> / {totalPossibleScore}</span>
              )}
            </div>
            <p className="text-gray-600 text-lg">
              Points {totalPossibleScore > 0 && `(${Math.round((totalScore / totalPossibleScore) * 100)}%)`}
            </p>
          </div>
        </Card>

        {/* Details Card */}
        {result && (
          <Card title="Exam Details" className="mb-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="flex items-start gap-3">
                <Calendar className="h-5 w-5 text-gray-400 mt-1" />
                <div>
                  <p className="text-sm text-gray-500">Submitted At</p>
                  <p className="font-medium text-gray-900">
                    {result.submitted_at ? formatDateTime(result.submitted_at) : 'Just now'}
                  </p>
                </div>
              </div>
              
              <div className="flex items-start gap-3">
                <Clock className="h-5 w-5 text-gray-400 mt-1" />
                <div>
                  <p className="text-sm text-gray-500">Status</p>
                  <p className="font-medium">
                    <span className="px-2 py-1 text-xs rounded-full bg-green-100 text-green-800">
                      {result.status || 'Submitted'}
                    </span>
                  </p>
                </div>
              </div>

              {answeredCount > 0 && (
                <>
                  <div className="flex items-start gap-3">
                    <CheckCircle className="h-5 w-5 text-gray-400 mt-1" />
                    <div>
                      <p className="text-sm text-gray-500">Questions Answered</p>
                      <p className="font-medium text-gray-900">{answeredCount}</p>
                    </div>
                  </div>

                  <div className="flex items-start gap-3">
                    <Award className="h-5 w-5 text-gray-400 mt-1" />
                    <div>
                      <p className="text-sm text-gray-500">Correct Answers</p>
                      <p className="font-medium text-gray-900">
                        {correctCount} / {answeredCount}
                      </p>
                    </div>
                  </div>
                </>
              )}
            </div>
          </Card>
        )}

        {/* Question-wise Scores */}
        {answers.length > 0 && (
          <Card title="Question-wise Scores" className="mb-6">
            <div className="space-y-3">
              {answers.map((answer, index) => {
                const question = answer.question || {};
                return (
                  <div key={answer.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center gap-3">
                      <span className="px-2 py-1 bg-blue-600 text-white text-sm font-medium rounded">
                        Q{index + 1}
                      </span>
                      {question.title && (
                        <span className="text-gray-700">{question.title}</span>
                      )}
                      {answer.is_correct !== null && (
                        answer.is_correct ? (
                          <CheckCircle className="h-5 w-5 text-green-600" />
                        ) : (
                          <span className="text-xs px-2 py-1 bg-red-100 text-red-800 rounded">Incorrect</span>
                        )
                      )}
                    </div>
                    <div className="flex items-center gap-2">
                      {answer.score !== null ? (
                        <span className="px-3 py-1 bg-blue-100 text-blue-800 font-bold rounded">
                          {answer.score} / {question.question_score || question.max_score || '?'} pts
                        </span>
                      ) : (
                        <span className="px-3 py-1 bg-yellow-100 text-yellow-800 text-sm rounded">
                          Pending Grading
                        </span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </Card>
        )}

        {/* Info Message */}
        <Card className="mb-6">
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <p className="text-sm text-blue-800">
              <strong>Note:</strong> Your answers have been recorded and graded automatically. 
              Text and image-based questions may require manual grading by instructors.
            </p>
          </div>
        </Card>

        {/* Actions */}
        <div className="flex justify-center">
          <Button onClick={() => navigate('/student')} size="lg">
            Back to Dashboard
          </Button>
        </div>
      </div>
    </div>
  );
};

export default Results;


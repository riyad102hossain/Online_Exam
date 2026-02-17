import { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, CheckCircle, XCircle, Edit } from 'lucide-react';
import Navbar from '../../components/common/Navbar';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Modal from '../../components/common/Modal';
import Loading from '../../components/common/Loading';
import resultService from '../../services/resultService';
import { formatDateTime } from '../../utils/formatters';
import ManualGradeForm from '../../components/admin/ManualGradeForm';

const ResultDetails = () => {
  const { attemptId } = useParams();
  const navigate = useNavigate();
  const [result, setResult] = useState(null);
  const [answers, setAnswers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [gradingAnswer, setGradingAnswer] = useState(null);
  const [isGradeModalOpen, setIsGradeModalOpen] = useState(false);

  const fetchResultDetails = useCallback(async () => {
    try {
      setLoading(true);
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
  }, [attemptId]);

  useEffect(() => {
    fetchResultDetails();
  }, [fetchResultDetails]);

  const handleGrade = (answer) => {
    setGradingAnswer(answer);
    setIsGradeModalOpen(true);
  };

  const handleGradeSuccess = () => {
    fetchResultDetails();
    setIsGradeModalOpen(false);
    setGradingAnswer(null);
  };

  if (loading) {
    return <Loading />;
  }

  if (!result) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <p className="text-gray-500">Result not found</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Button
          variant="outline"
          onClick={() => navigate(-1)}
          className="mb-4 flex items-center gap-2"
        >
          <ArrowLeft className="h-4 w-4" />
          Back
        </Button>

        {/* Result Summary */}
        <Card className="mb-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-4">
            Exam Result: {result.exam.title}
          </h1>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <span className="text-sm text-gray-500">Student ID</span>
              <p className="font-medium text-gray-900">{result.student_id}</p>
            </div>
            <div>
              <span className="text-sm text-gray-500">Status</span>
              <p className="font-medium">
                <span className="px-2 py-1 text-xs rounded-full bg-green-100 text-green-800">
                  {result.status}
                </span>
              </p>
            </div>
            <div>
              <span className="text-sm text-gray-500">Total Score</span>
              <p className="text-2xl font-bold text-blue-600">{result.total_score || 0}</p>
            </div>
            <div>
              <span className="text-sm text-gray-500">Submitted At</span>
              <p className="font-medium text-gray-900">
                {result.submitted_at ? formatDateTime(result.submitted_at) : '-'}
              </p>
            </div>
          </div>
        </Card>

        {/* Grading Summary */}
        {answers.length > 0 && (() => {
          const textQuestions = answers.filter(a => 
            ['text', 'image_upload'].includes(a.question?.type)
          );
          const needsGrading = textQuestions.filter(a => a.score === null);
          
          if (textQuestions.length === 0) return null;
          
          return (
            <Card className="mb-6">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-1">
                    Manual Grading Required
                  </h3>
                  <p className="text-sm text-gray-600">
                    {textQuestions.length} text/image question(s) in this exam
                  </p>
                </div>
                <div className="text-center">
                  {needsGrading.length > 0 ? (
                    <>
                      <p className="text-3xl font-bold text-yellow-600">{needsGrading.length}</p>
                      <p className="text-sm text-gray-600">Need Grading</p>
                    </>
                  ) : (
                    <>
                      <p className="text-3xl font-bold text-green-600">✓</p>
                      <p className="text-sm text-gray-600">All Graded</p>
                    </>
                  )}
                </div>
              </div>
            </Card>
          );
        })()}

        {/* Answers */}
        <Card title="Answers">
          {answers.length === 0 ? (
            <p className="text-gray-500 text-center py-4">No answers submitted</p>
          ) : (
            <div className="space-y-6">
              {answers.map((answer, index) => {
                const question = answer.question || {};
                const isTextOrImage = ['TEXT', 'IMAGE_UPLOAD'].includes(question.type);
                const needsGrading = isTextOrImage && answer.score === null;
                
                return (
                  <div key={answer.id} className="border-b border-gray-200 pb-6 last:border-0">
                    <div className="flex justify-between items-start mb-3">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <span className="px-2 py-1 bg-blue-600 text-white text-sm font-medium rounded">
                            Q{index + 1}
                          </span>
                          <span className="px-2 py-1 text-xs font-medium rounded bg-gray-100 text-gray-800">
                            {question.type?.replace('_', ' ').toUpperCase()}
                          </span>
                          {answer.is_correct !== null && (
                            answer.is_correct ? (
                              <CheckCircle className="h-5 w-5 text-green-600" />
                            ) : (
                              <XCircle className="h-5 w-5 text-red-600" />
                            )
                          )}
                          {needsGrading && (
                            <span className="px-2 py-1 text-xs font-medium rounded bg-yellow-100 text-yellow-800 animate-pulse">
                              Needs Grading
                            </span>
                          )}
                        </div>
                        {question.title && (
                          <h4 className="font-medium text-gray-900">{question.title}</h4>
                        )}
                      </div>
                      <div className="flex items-center gap-2">
                        {answer.score !== null ? (
                          <span className="px-3 py-1 bg-blue-100 text-blue-800 font-medium rounded">
                            Score: {answer.score} / {question.question_score || question.max_score || '?'}
                          </span>
                        ) : isTextOrImage && (
                          <span className="px-3 py-1 bg-gray-100 text-gray-600 font-medium rounded">
                            Not Graded
                          </span>
                        )}
                        {isTextOrImage && (
                          <Button
                            size="sm"
                            variant={needsGrading ? "primary" : "outline"}
                            onClick={() => handleGrade(answer)}
                            className="flex items-center gap-1"
                          >
                            <Edit className="h-4 w-4" />
                            {needsGrading ? 'Grade Now' : 'Re-grade'}
                          </Button>
                        )}
                      </div>
                    </div>

                    <div className="bg-gray-50 p-4 rounded-lg">
                      <p className="text-sm text-gray-500 mb-2">Student Answer:</p>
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
                  </div>
                );
              })}
            </div>
          )}
        </Card>

        {/* Manual Grade Modal */}
        {isGradeModalOpen && gradingAnswer && (
          <Modal
            isOpen={isGradeModalOpen}
            onClose={() => setIsGradeModalOpen(false)}
            title="Manual Grading"
          >
            <ManualGradeForm
              answer={gradingAnswer}
              onSuccess={handleGradeSuccess}
              onCancel={() => setIsGradeModalOpen(false)}
            />
          </Modal>
        )}
      </div>
    </div>
  );
};

export default ResultDetails;


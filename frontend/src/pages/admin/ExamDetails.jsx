import { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, Plus, Trash2, Users } from 'lucide-react';
import Navbar from '../../components/common/Navbar';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Modal from '../../components/common/Modal';
import Loading from '../../components/common/Loading';
import examService from '../../services/examService';
import resultService from '../../services/resultService';
import { formatDateTime, formatDuration, getQuestionTypeLabel } from '../../utils/formatters';
import AddQuestionModal from '../../components/admin/AddQuestionModal';

const ExamDetails = () => {
  const { examId } = useParams();
  const navigate = useNavigate();
  const [exam, setExam] = useState(null);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isAddQuestionModalOpen, setIsAddQuestionModalOpen] = useState(false);

  const fetchExamDetails = useCallback(async () => {
    try {
      setLoading(true);
      const response = await examService.getExam(examId);
      setExam(response);
    } catch (error) {
      console.error('Failed to fetch exam details:', error);
    } finally {
      setLoading(false);
    }
  }, [examId]);

  const fetchExamResults = useCallback(async () => {
    try {
      const response = await resultService.getAllExamResults(examId);
      setResults(response);
    } catch (error) {
      console.error('Failed to fetch exam results:', error);
    }
  }, [examId]);

  useEffect(() => {
    fetchExamDetails();
    fetchExamResults();
  }, [fetchExamDetails, fetchExamResults]);

  const handleRemoveQuestion = async (questionId) => {
    if (window.confirm('Are you sure you want to remove this question from the exam?')) {
      try {
        await examService.removeQuestionFromExam(examId, questionId);
        fetchExamDetails();
      } catch (error) {
        console.error('Failed to remove question:', error);
        alert('Failed to remove question');
      }
    }
  };

  const handleAddQuestionSuccess = () => {
    fetchExamDetails();
    setIsAddQuestionModalOpen(false);
  };

  const handleViewResult = (attemptId) => {
    navigate(`/admin/results/${attemptId}`);
  };

  if (loading) {
    return <Loading />;
  }

  if (!exam) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <p className="text-gray-500">Exam not found</p>
        </div>
      </div>
    );
  }

  const totalScore = exam.exam_questions?.reduce((sum, eq) => sum + eq.question_score, 0) || 0;

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Button
          variant="outline"
          onClick={() => navigate('/admin/exams')}
          className="mb-4 flex items-center gap-2"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Exams
        </Button>

        {/* Exam Info */}
        <Card className="mb-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-4">{exam.title}</h1>
          {exam.description && (
            <p className="text-gray-600 mb-4">{exam.description}</p>
          )}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
            <div>
              <span className="text-gray-500">Start Time:</span>
              <p className="font-medium">{formatDateTime(exam.start_time)}</p>
            </div>
            <div>
              <span className="text-gray-500">End Time:</span>
              <p className="font-medium">{formatDateTime(exam.end_time)}</p>
            </div>
            <div>
              <span className="text-gray-500">Duration:</span>
              <p className="font-medium">{formatDuration(exam.duration)}</p>
            </div>
            <div>
              <span className="text-gray-500">Status:</span>
              <p className="font-medium">
                {exam.is_published ? (
                  <span className="text-green-600">Published</span>
                ) : (
                  <span className="text-gray-600">Draft</span>
                )}
              </p>
            </div>
          </div>
        </Card>

        {/* Questions */}
        <Card
          title={`Questions (${exam.exam_questions?.length || 0}) - Total Score: ${totalScore}`}
          actions={
            <Button
              size="sm"
              onClick={() => setIsAddQuestionModalOpen(true)}
              className="flex items-center gap-2"
            >
              <Plus className="h-4 w-4" />
              Add Question
            </Button>
          }
          className="mb-6"
        >
          {!exam.exam_questions || exam.exam_questions.length === 0 ? (
            <p className="text-gray-500 text-center py-4">No questions added yet</p>
          ) : (
            <div className="space-y-4">
              {exam.exam_questions
                .sort((a, b) => a.order - b.order)
                .map((eq) => (
                  <div
                    key={eq.id}
                    className="flex justify-between items-start p-4 bg-gray-50 rounded-lg"
                  >
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <span className="px-2 py-1 bg-blue-600 text-white text-xs font-medium rounded">
                          Q{eq.order}
                        </span>
                        <span className="px-2 py-1 text-xs font-medium rounded bg-blue-100 text-blue-800">
                          {getQuestionTypeLabel(eq.question.type)}
                        </span>
                        <span className="px-2 py-1 text-xs font-medium rounded bg-green-100 text-green-800">
                          {eq.question_score} points
                        </span>
                      </div>
                      <h4 className="font-medium text-gray-900">{eq.question.title}</h4>
                      {eq.question.description && (
                        <p className="text-sm text-gray-600 mt-1">{eq.question.description}</p>
                      )}
                    </div>
                    <Button
                      variant="danger"
                      size="sm"
                      onClick={() => handleRemoveQuestion(eq.question_id)}
                      className="ml-4"
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                ))}
            </div>
          )}
        </Card>

        {/* Results */}
        <Card
          title={
            <span className="flex items-center gap-2">
              <Users className="h-5 w-5" />
              Student Results ({results.length})
            </span>
          }
        >
          {results.filter(r => r.status === 'SUBMITTED').length === 0 ? (
            <p className="text-gray-500 text-center py-4">No students have submitted this exam yet</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Student ID
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Status
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Score
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Submitted At
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {results.filter(r => r.status === 'SUBMITTED').map((result) => (
                    <tr key={result.id}>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {result.student_id}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="px-2 py-1 text-xs font-medium rounded-full bg-green-100 text-green-800">
                          {result.status}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                        {result.total_score !== null ? result.total_score : 0} / {totalScore}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {result.submitted_at ? formatDateTime(result.submitted_at) : '-'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm">
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => handleViewResult(result.id)}
                        >
                          View
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>

        {/* Add Question Modal */}
        {isAddQuestionModalOpen && (
          <Modal
            isOpen={isAddQuestionModalOpen}
            onClose={() => setIsAddQuestionModalOpen(false)}
            title="Add Question to Exam"
            size="lg"
          >
            <AddQuestionModal
              examId={examId}
              existingQuestions={exam.exam_questions || []}
              onSuccess={handleAddQuestionSuccess}
              onCancel={() => setIsAddQuestionModalOpen(false)}
            />
          </Modal>
        )}
      </div>
    </div>
  );
};

export default ExamDetails;


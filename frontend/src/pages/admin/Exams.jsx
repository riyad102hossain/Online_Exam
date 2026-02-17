import { useState, useEffect } from 'react';
import { Plus, Eye, Pencil, Trash2, CheckCircle, XCircle } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import Navbar from '../../components/common/Navbar';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Modal from '../../components/common/Modal';
import Loading from '../../components/common/Loading';
import examService from '../../services/examService';
import { formatDateTime, formatDuration } from '../../utils/formatters';
import ExamForm from '../../components/admin/ExamForm';

const Exams = () => {
  const [exams, setExams] = useState([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [isFormModalOpen, setIsFormModalOpen] = useState(false);
  const [editingExam, setEditingExam] = useState(null);
  const navigate = useNavigate();

  const fetchExams = async () => {
    try {
      setLoading(true);
      const response = await examService.getExams({ page, page_size: 10 });
      setExams(response.items);
      setTotalPages(response.pages);
    } catch (error) {
      console.error('Failed to fetch exams:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchExams();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page]);

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this exam?')) {
      try {
        await examService.deleteExam(id);
        fetchExams();
      } catch (error) {
        console.error('Failed to delete exam:', error);
        alert('Failed to delete exam');
      }
    }
  };

  const handleTogglePublish = async (exam) => {
    try {
      if (exam.is_published) {
        await examService.unpublishExam(exam.id);
      } else {
        await examService.publishExam(exam.id);
      }
      fetchExams();
    } catch (error) {
      console.error('Failed to toggle publish status:', error);
      alert(error.response?.data?.detail || 'Failed to update publish status');
    }
  };

  const handleEdit = (exam) => {
    setEditingExam(exam);
    setIsFormModalOpen(true);
  };

  const handleFormClose = () => {
    setIsFormModalOpen(false);
    setEditingExam(null);
  };

  const handleFormSuccess = () => {
    fetchExams();
    handleFormClose();
  };

  const handleViewDetails = (examId) => {
    navigate(`/admin/exams/${examId}`);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Exams</h1>
          <Button
            onClick={() => setIsFormModalOpen(true)}
            className="flex items-center gap-2"
          >
            <Plus className="h-4 w-4" />
            Create Exam
          </Button>
        </div>

        {loading ? (
          <Loading message="Loading exams..." />
        ) : exams.length === 0 ? (
          <Card>
            <div className="text-center py-8">
              <p className="text-gray-500">No exams found</p>
            </div>
          </Card>
        ) : (
          <>
            <div className="space-y-4">
              {exams.map((exam) => (
                <Card key={exam.id}>
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        {exam.is_published ? (
                          <span className="px-2 py-1 text-xs font-medium rounded-full bg-green-100 text-green-800 flex items-center gap-1">
                            <CheckCircle className="h-3 w-3" />
                            Published
                          </span>
                        ) : (
                          <span className="px-2 py-1 text-xs font-medium rounded-full bg-gray-100 text-gray-800 flex items-center gap-1">
                            <XCircle className="h-3 w-3" />
                            Draft
                          </span>
                        )}
                      </div>
                      <h3 className="text-lg font-semibold text-gray-900 mb-2">
                        {exam.title}
                      </h3>
                      {exam.description && (
                        <p className="text-gray-600 text-sm mb-3">{exam.description}</p>
                      )}
                      <div className="grid grid-cols-2 md:grid-cols-3 gap-4 text-sm">
                        <div>
                          <span className="text-gray-500">Start:</span>
                          <p className="font-medium">{formatDateTime(exam.start_time)}</p>
                        </div>
                        <div>
                          <span className="text-gray-500">End:</span>
                          <p className="font-medium">{formatDateTime(exam.end_time)}</p>
                        </div>
                        <div>
                          <span className="text-gray-500">Duration:</span>
                          <p className="font-medium">{formatDuration(exam.duration)}</p>
                        </div>
                      </div>
                    </div>
                    <div className="flex flex-col gap-2 ml-4">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleViewDetails(exam.id)}
                        className="flex items-center gap-1"
                      >
                        <Eye className="h-4 w-4" />
                        Details
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleEdit(exam)}
                        className="flex items-center gap-1"
                      >
                        <Pencil className="h-4 w-4" />
                        Edit
                      </Button>
                      <Button
                        variant={exam.is_published ? 'secondary' : 'success'}
                        size="sm"
                        onClick={() => handleTogglePublish(exam)}
                      >
                        {exam.is_published ? 'Unpublish' : 'Publish'}
                      </Button>
                      <Button
                        variant="danger"
                        size="sm"
                        onClick={() => handleDelete(exam.id)}
                        className="flex items-center gap-1"
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                </Card>
              ))}
            </div>

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="flex justify-center gap-2 mt-6">
                <Button
                  variant="outline"
                  disabled={page === 1}
                  onClick={() => setPage(page - 1)}
                >
                  Previous
                </Button>
                <span className="px-4 py-2 text-gray-700">
                  Page {page} of {totalPages}
                </span>
                <Button
                  variant="outline"
                  disabled={page === totalPages}
                  onClick={() => setPage(page + 1)}
                >
                  Next
                </Button>
              </div>
            )}
          </>
        )}

        {/* Exam Form Modal */}
        {isFormModalOpen && (
          <Modal
            isOpen={isFormModalOpen}
            onClose={handleFormClose}
            title={editingExam ? 'Edit Exam' : 'Create Exam'}
            size="lg"
          >
            <ExamForm
              exam={editingExam}
              onSuccess={handleFormSuccess}
              onCancel={handleFormClose}
            />
          </Modal>
        )}
      </div>
    </div>
  );
};

export default Exams;


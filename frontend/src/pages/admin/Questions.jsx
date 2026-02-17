import { useState, useEffect } from 'react';
import { Plus, Upload, Search, Filter, Pencil, Trash2 } from 'lucide-react';
import Navbar from '../../components/common/Navbar';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Modal from '../../components/common/Modal';
import Loading from '../../components/common/Loading';
import questionService from '../../services/questionService';
import { getQuestionTypeLabel } from '../../utils/formatters';
import QuestionForm from '../../components/admin/QuestionForm';
import ExcelImport from '../../components/admin/ExcelImport';

const Questions = () => {
  const [questions, setQuestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [search, setSearch] = useState('');
  const [selectedType, setSelectedType] = useState('');
  const [isFormModalOpen, setIsFormModalOpen] = useState(false);
  const [isImportModalOpen, setIsImportModalOpen] = useState(false);
  const [editingQuestion, setEditingQuestion] = useState(null);

  const fetchQuestions = async () => {
    try {
      setLoading(true);
      const params = {
        page,
        page_size: 10,
        ...(search && { search }),
        ...(selectedType && { question_type: selectedType }),
      };
      const response = await questionService.getQuestions(params);
      setQuestions(response.items);
      setTotalPages(response.pages);
    } catch (error) {
      console.error('Failed to fetch questions:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchQuestions();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page, search, selectedType]);

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this question?')) {
      try {
        await questionService.deleteQuestion(id);
        fetchQuestions();
      } catch (error) {
        console.error('Failed to delete question:', error);
        alert('Failed to delete question');
      }
    }
  };

  const handleEdit = (question) => {
    setEditingQuestion(question);
    setIsFormModalOpen(true);
  };

  const handleFormClose = () => {
    setIsFormModalOpen(false);
    setEditingQuestion(null);
  };

  const handleFormSuccess = () => {
    fetchQuestions();
    handleFormClose();
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Questions</h1>
          <div className="flex gap-2">
            <Button
              variant="outline"
              onClick={() => setIsImportModalOpen(true)}
              className="flex items-center gap-2"
            >
              <Upload className="h-4 w-4" />
              Import Excel
            </Button>
            <Button
              onClick={() => setIsFormModalOpen(true)}
              className="flex items-center gap-2"
            >
              <Plus className="h-4 w-4" />
              Add Question
            </Button>
          </div>
        </div>

        {/* Filters */}
        <Card className="mb-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <Input
                placeholder="Search questions..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
            <div>
              <select
                value={selectedType}
                onChange={(e) => setSelectedType(e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              >
                <option value="">All Types</option>
                <option value="SINGLE_CHOICE">Single Choice</option>
                <option value="MULTI_CHOICE">Multiple Choice</option>
                <option value="TEXT">Text</option>
                <option value="IMAGE_UPLOAD">Image Upload</option>
              </select>
            </div>
          </div>
        </Card>

        {/* Questions List */}
        {loading ? (
          <Loading message="Loading questions..." />
        ) : questions.length === 0 ? (
          <Card>
            <div className="text-center py-8">
              <p className="text-gray-500">No questions found</p>
            </div>
          </Card>
        ) : (
          <>
            <div className="space-y-4">
              {questions.map((question) => (
                <Card key={question.id}>
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <span className="px-2 py-1 text-xs font-medium rounded-full bg-blue-100 text-blue-800">
                          {getQuestionTypeLabel(question.type)}
                        </span>
                        <span className="px-2 py-1 text-xs font-medium rounded-full bg-gray-100 text-gray-800">
                          {question.complexity}
                        </span>
                      </div>
                      <h3 className="text-lg font-semibold text-gray-900 mb-2">
                        {question.title}
                      </h3>
                      {question.description && (
                        <p className="text-gray-600 text-sm mb-2">{question.description}</p>
                      )}
                      {question.tags && question.tags.length > 0 && (
                        <div className="flex flex-wrap gap-1">
                          {question.tags.map((tag, index) => (
                            <span
                              key={index}
                              className="px-2 py-1 text-xs bg-gray-200 text-gray-700 rounded"
                            >
                              {tag}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                    <div className="flex gap-2 ml-4">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleEdit(question)}
                        className="flex items-center gap-1"
                      >
                        <Pencil className="h-4 w-4" />
                      </Button>
                      <Button
                        variant="danger"
                        size="sm"
                        onClick={() => handleDelete(question.id)}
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

        {/* Question Form Modal */}
        {isFormModalOpen && (
          <Modal
            isOpen={isFormModalOpen}
            onClose={handleFormClose}
            title={editingQuestion ? 'Edit Question' : 'Add Question'}
            size="lg"
          >
            <QuestionForm
              question={editingQuestion}
              onSuccess={handleFormSuccess}
              onCancel={handleFormClose}
            />
          </Modal>
        )}

        {/* Excel Import Modal */}
        {isImportModalOpen && (
          <Modal
            isOpen={isImportModalOpen}
            onClose={() => setIsImportModalOpen(false)}
            title="Import Questions from Excel"
            size="lg"
          >
            <ExcelImport
              onSuccess={() => {
                setIsImportModalOpen(false);
                fetchQuestions();
              }}
              onCancel={() => setIsImportModalOpen(false)}
            />
          </Modal>
        )}
      </div>
    </div>
  );
};

export default Questions;


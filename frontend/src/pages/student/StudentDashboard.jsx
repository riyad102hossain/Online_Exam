import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { BookOpen, Clock, Calendar, PlayCircle } from 'lucide-react';
import Navbar from '../../components/common/Navbar';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import examService from '../../services/examService';
import { formatDateTime, formatDuration } from '../../utils/formatters';

const StudentDashboard = () => {
  const [exams, setExams] = useState([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const navigate = useNavigate();

  const fetchAvailableExams = async () => {
    try {
      setLoading(true);
      const response = await examService.getAvailableExams({ page, page_size: 10 });
      setExams(response.items);
      setTotalPages(response.pages);
    } catch (error) {
      console.error('Failed to fetch available exams:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAvailableExams();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page]);

  const handleStartExam = (examId) => {
    navigate(`/student/exams/${examId}`);
  };

  const isExamAvailable = (exam) => {
    const now = new Date();
    const startTime = new Date(exam.start_time);
    const endTime = new Date(exam.end_time);
    return now >= startTime && now <= endTime;
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Available Exams</h1>

        {loading ? (
          <Loading message="Loading exams..." />
        ) : exams.length === 0 ? (
          <Card>
            <div className="text-center py-12">
              <BookOpen className="h-16 w-16 text-gray-400 mx-auto mb-4" />
              <p className="text-xl text-gray-500">No exams available at the moment</p>
              <p className="text-gray-400 mt-2">Check back later for new exams</p>
            </div>
          </Card>
        ) : (
          <>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {exams.map((exam) => {
                const available = isExamAvailable(exam);
                return (
                  <Card key={exam.id} className="hover:shadow-lg transition-shadow">
                    <div className="flex flex-col h-full">
                      <div className="flex-1">
                        <h3 className="text-xl font-semibold text-gray-900 mb-3">
                          {exam.title}
                        </h3>
                        {exam.description && (
                          <p className="text-gray-600 mb-4">{exam.description}</p>
                        )}
                        
                        <div className="space-y-2 text-sm">
                          <div className="flex items-center gap-2 text-gray-700">
                            <Calendar className="h-4 w-4 text-blue-600" />
                            <span className="font-medium">Start:</span>
                            <span>{formatDateTime(exam.start_time)}</span>
                          </div>
                          <div className="flex items-center gap-2 text-gray-700">
                            <Calendar className="h-4 w-4 text-red-600" />
                            <span className="font-medium">End:</span>
                            <span>{formatDateTime(exam.end_time)}</span>
                          </div>
                          <div className="flex items-center gap-2 text-gray-700">
                            <Clock className="h-4 w-4 text-green-600" />
                            <span className="font-medium">Duration:</span>
                            <span>{formatDuration(exam.duration)}</span>
                          </div>
                        </div>
                      </div>

                      <div className="mt-6">
                        {available ? (
                          <Button
                            fullWidth
                            onClick={() => handleStartExam(exam.id)}
                            className="flex items-center justify-center gap-2"
                          >
                            <PlayCircle className="h-5 w-5" />
                            Start Exam
                          </Button>
                        ) : (
                          <Button
                            fullWidth
                            disabled
                            variant="secondary"
                          >
                            Not Available
                          </Button>
                        )}
                      </div>
                    </div>
                  </Card>
                );
              })}
            </div>

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="flex justify-center gap-2 mt-8">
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
      </div>
    </div>
  );
};

export default StudentDashboard;


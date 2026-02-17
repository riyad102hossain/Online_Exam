import { Navigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import Loading from './Loading';

const ProtectedRoute = ({ children, requireAdmin = false, requireStudent = false }) => {
  const { loading, isAuthenticated, isAdmin, isStudent } = useAuth();

  if (loading) {
    return <Loading />;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (requireAdmin && !isAdmin) {
    return <Navigate to="/student" replace />;
  }

  if (requireStudent && !isStudent) {
    return <Navigate to="/admin" replace />;
  }

  return children;
};

export default ProtectedRoute;


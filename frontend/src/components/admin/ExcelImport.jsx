import { useState } from 'react';
import { Upload, CheckCircle, XCircle } from 'lucide-react';
import Button from '../common/Button';
import questionService from '../../services/questionService';

const ExcelImport = ({ onSuccess, onCancel }) => {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setPreview(null);
      setError('');
    }
  };

  const handlePreview = async () => {
    if (!file) {
      setError('Please select a file');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const result = await questionService.importExcelPreview(file);
      setPreview(result);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to preview file');
    } finally {
      setLoading(false);
    }
  };

  const handleImport = async () => {
    if (!file) {
      setError('Please select a file');
      return;
    }

    setLoading(true);
    setError('');

    try {
      await questionService.importExcelConfirm(file);
      onSuccess();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to import questions');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg">
          {error}
        </div>
      )}

      {/* File Upload */}
      <div className="mb-6">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Select Excel File
        </label>
        <div className="flex items-center gap-4">
          <input
            type="file"
            accept=".xlsx,.xls"
            onChange={handleFileChange}
            className="flex-1 text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
          />
          <Button
            variant="outline"
            onClick={handlePreview}
            disabled={!file || loading}
          >
            {loading ? 'Loading...' : 'Preview'}
          </Button>
        </div>
        <p className="mt-2 text-xs text-gray-500">
          Upload an Excel file (.xlsx) with questions. Download the template for the required format.
        </p>
      </div>

      {/* Preview Results */}
      {preview && (
        <div className="mb-6">
          <div className="grid grid-cols-3 gap-4 mb-4">
            <div className="p-4 bg-blue-50 rounded-lg">
              <p className="text-sm text-gray-600">Total Rows</p>
              <p className="text-2xl font-bold text-blue-600">{preview.total_rows}</p>
            </div>
            <div className="p-4 bg-green-50 rounded-lg">
              <p className="text-sm text-gray-600">Valid Questions</p>
              <p className="text-2xl font-bold text-green-600">{preview.valid_count}</p>
            </div>
            <div className="p-4 bg-red-50 rounded-lg">
              <p className="text-sm text-gray-600">Errors</p>
              <p className="text-2xl font-bold text-red-600">{preview.error_count}</p>
            </div>
          </div>

          {/* Errors */}
          {preview.errors && preview.errors.length > 0 && (
            <div className="mb-4">
              <h4 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
                <XCircle className="h-5 w-5 text-red-600" />
                Errors Found
              </h4>
              <div className="max-h-48 overflow-y-auto space-y-2">
                {preview.errors.map((error, index) => (
                  <div key={index} className="p-3 bg-red-50 border border-red-200 rounded text-sm">
                    <p className="font-medium text-red-800">Row {error.row}</p>
                    <p className="text-red-600">{error.error}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Valid Questions Preview */}
          {preview.valid_questions && preview.valid_questions.length > 0 && (
            <div>
              <h4 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
                <CheckCircle className="h-5 w-5 text-green-600" />
                Valid Questions ({preview.valid_questions.length})
              </h4>
              <div className="max-h-64 overflow-y-auto space-y-2">
                {preview.valid_questions.slice(0, 5).map((q, index) => (
                  <div key={index} className="p-3 bg-green-50 border border-green-200 rounded text-sm">
                    <p className="font-medium text-gray-900">{q.title}</p>
                    <p className="text-xs text-gray-600">
                      Type: {q.type} | Complexity: {q.complexity}
                    </p>
                  </div>
                ))}
                {preview.valid_questions.length > 5 && (
                  <p className="text-sm text-gray-500 text-center">
                    ... and {preview.valid_questions.length - 5} more
                  </p>
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Actions */}
      <div className="flex justify-end gap-2">
        <Button variant="outline" onClick={onCancel} disabled={loading}>
          Cancel
        </Button>
        <Button
          onClick={handleImport}
          disabled={!preview || preview.error_count > 0 || loading}
        >
          {loading ? 'Importing...' : 'Import Questions'}
        </Button>
      </div>
    </div>
  );
};

export default ExcelImport;


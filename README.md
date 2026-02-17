# Online Exam System

A full-stack web application for conducting online exams with automatic grading, Excel import, and real-time result tracking.

## 🌟 Features

### For Students
- 📝 **Take Exams**: Interactive exam interface with timer and auto-save
- ⏰ **Auto-Submit**: Automatic submission when time runs out
- 📊 **View Results**: Instant results with detailed score breakdown
- 🔄 **Resume Support**: Resume incomplete exams from where you left off
- 🎯 **Multiple Question Types**: Single choice, multiple choice, text, and image upload

### For Admins
- 📚 **Question Bank Management**: Create, edit, and organize questions
- 📥 **Excel Import**: Bulk import questions from Excel files
- 🎓 **Exam Creation**: Build exams by selecting questions from the question bank
- 📊 **Results Dashboard**: View all student submissions and scores
- ✍️ **Manual Grading**: Grade text and image-based answers
- 📈 **Analytics**: Track exam performance and statistics

### General Features
- 🔐 **Secure Authentication**: JWT-based authentication with role-based access
- 📱 **Responsive Design**: Works seamlessly on desktop and mobile devices
- ⚡ **Real-time Updates**: Live exam timer and instant score calculations
- 🎨 **Modern UI**: Clean and intuitive interface with Tailwind CSS
- 🧪 **Auto-Grading**: Automatic grading for objective questions with partial credit support
- 📂 **File Upload**: Support for image uploads in exam questions

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern, fast Python web framework
- **PostgreSQL** - Robust relational database
- **SQLAlchemy** - ORM with async support
- **Alembic** - Database migrations
- **Pydantic** - Data validation
- **JWT** - Authentication and authorization
- **Pandas/OpenPyXL** - Excel file processing

### Frontend
- **React 18** - UI library
- **React Router** - Client-side routing
- **Axios** - HTTP client
- **Tailwind CSS** - Utility-first CSS framework
- **Lucide React** - Icon library
- **date-fns** - Date formatting
- **Vite** - Build tool and dev server

## 📋 Prerequisites

- Python 3.12+
- Node.js 18+
- PostgreSQL 14+
- UV package manager ([Install UV](https://github.com/astral-sh/uv))

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/online_exam.git
cd online_exam
```

### 2. Install UV Package Manager (if not installed)

```bash
# On macOS and Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Verify installation
uv --version
```

Alternatively, install via pip:
```bash
pip install uv
```

### 3. Backend Setup

```bash
# Install dependencies (creates venv automatically)
uv sync

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 4. Database Setup

```bash
# Create PostgreSQL database
createdb online_exam

# Create .env file
cp .env.example .env
```

Edit `.env` file with your configuration:

```env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/online_exam
SECRET_KEY=your-secret-key-here
DEBUG=False
```

### 5. Run Migrations

```bash
alembic upgrade head
```

### 6. Create Admin User (Optional)

```bash
python -m app.scripts.create_admin
```

### 7. Frontend Setup

```bash
cd frontend
npm install
```

## 🎮 Running the Application

### Start Backend Server

```bash
# From project root
uvicorn app.main:app --reload
```

Backend will be available at: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

### Start Frontend Development Server

```bash
# From frontend directory
npm run dev
```

Frontend will be available at: `http://localhost:5173`

## 🧪 Testing

### Run Backend Tests

```bash
# Test dependencies are already installed with uv sync

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

### Test Results
- 19 comprehensive unit tests covering:
  - Single-choice question grading
  - Multi-choice question grading with partial credit
  - Excel parsing and validation
  - Error handling and edge cases

## 📁 Project Structure

```
online_exam/
├── alembic/                # Database migrations
│   └── versions/
├── app/                    # Backend application
│   ├── api/               # API endpoints
│   │   └── v1/           # API version 1
│   ├── core/             # Core functionality (auth, dependencies)
│   ├── crud/             # Database operations
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Business logic
│   └── utils/            # Utility functions
├── frontend/              # React frontend
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── contexts/     # React contexts
│   │   ├── pages/        # Page components
│   │   ├── services/     # API services
│   │   └── utils/        # Utility functions
│   └── dist/             # Build output
├── tests/                 # Backend tests
│   ├── unit/             # Unit tests
│   └── integration/      # Integration tests
├── uploads/              # File uploads directory
└── pyproject.toml        # Python project configuration
```

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Main Endpoints

#### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login
- `GET /api/v1/auth/me` - Get current user

#### Exams (Admin)
- `GET /api/v1/exams` - List all exams
- `POST /api/v1/exams` - Create exam
- `PUT /api/v1/exams/{id}` - Update exam
- `DELETE /api/v1/exams/{id}` - Delete exam
- `PATCH /api/v1/exams/{id}/publish` - Publish exam

#### Questions (Admin)
- `GET /api/v1/questions` - List questions
- `POST /api/v1/questions` - Create question
- `POST /api/v1/questions/import-excel` - Import from Excel

#### Student Exams
- `GET /api/v1/student/exams/available` - List available exams
- `POST /api/v1/student/exams/{id}/start` - Start exam
- `POST /api/v1/student/exams/attempts/{id}/submit` - Submit exam

#### Results
- `GET /api/v1/results/exams/{id}` - Get exam results (Admin)
- `GET /api/v1/results/attempts/{id}` - Get attempt details

## 📝 Excel Import Format

Questions can be imported using Excel files with the following columns:

| Column | Type | Required | Description |
|--------|------|----------|-------------|
| title | String | Yes | Question title |
| description | String | No | Question description |
| complexity | String | Yes | Difficulty level (e.g., "Easy", "Medium", "Hard") |
| type | String | Yes | SINGLE_CHOICE, MULTI_CHOICE, TEXT, IMAGE_UPLOAD |
| options | JSON | Yes* | Array of options ["Option 1", "Option 2", ...] |
| correct_answers | String/JSON | Yes* | Correct answer(s) |
| max_score | Integer | Yes | Maximum score (default: 1) |
| tags | String | No | Comma-separated tags |

*Required for SINGLE_CHOICE and MULTI_CHOICE types

### Example Excel Format

```csv
title,description,complexity,type,options,correct_answers,max_score,tags
"What is 2+2?","Basic math","Easy","SINGLE_CHOICE","[""2"",""3"",""4"",""5""]","4",1,"math,basic"
"Select all even numbers","","Medium","MULTI_CHOICE","[""1"",""2"",""3"",""4""]","[""2"",""4""]",2,"math,logic"
```

## 🎨 Default Credentials

For testing purposes (if seed data is used):

**Admin:**
- Email: `admin@example.com`
- Password: `admin123`

**Student:**
- Email: `student@example.com`
- Password: `student123`

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| DATABASE_URL | PostgreSQL connection string | Required |
| SECRET_KEY | JWT secret key | Required |
| DEBUG | Debug mode | False |
| ACCESS_TOKEN_EXPIRE_MINUTES | JWT token expiry | 30 |
| UPLOAD_DIR | Upload directory path | ./uploads |
| MAX_UPLOAD_SIZE_MB | Max file upload size | 10 |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🐛 Known Issues

- Ensure PostgreSQL is running before starting the backend
- Clear browser cache if you encounter authentication issues after updates
- Excel import requires proper JSON formatting for options and multi-choice answers

## 📞 Support

For issues and questions:
- Create an issue on GitHub
- Check existing issues for solutions

## 🙏 Acknowledgments

- FastAPI for the excellent backend framework
- React team for the amazing frontend library
- Tailwind CSS for the beautiful styling utilities
- All open-source contributors

---

Made with ❤️ for better online education


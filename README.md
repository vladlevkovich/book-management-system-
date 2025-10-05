# Book Management System

A robust and scalable book management system built with FastAPI and PostgreSQL. This system provides comprehensive book management capabilities with advanced features like fuzzy search, bulk upload, and JWT-based authentication.

## 🚀 Features

- **Complete CRUD Operations** - Create, read, update, and delete books
- **Advanced Search** - Fuzzy search across book titles and authors
- **Bulk Upload** - Import multiple books from JSON files
- **Authentication** - JWT-based security with user registration and login
- **Pagination & Filtering** - Efficient data retrieval with sorting and filtering
- **Many-to-Many Relationships** - Books can have multiple authors and genres
- **Async Operations** - High-performance asynchronous database operations

## 🏗️ Architecture

The project follows Clean Architecture principles with clear separation of concerns:

```
app/
├── src/
│   ├── containers/          # Dependency Injection
│   ├── core/               # Core functionality (auth, config, database)
│   ├── middleware/         # Authentication middleware
│   ├── models/             # SQLAlchemy models
│   ├── repository/         # Data access layer
│   ├── routers/           # API endpoints
│   ├── schemas/           # Pydantic models for validation
│   └── services/          # Business logic layer
├── alembic/               # Database migrations
└── main.py               # Application entry point
```

## 🛠️ Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy 2.0
- **Authentication**: JWT
- **Password Hashing**: Bcrypt
- **Validation**: Pydantic
- **Migrations**: Alembic
- **Async**: AsyncPG

## 📋 Prerequisites

- Python 3.11+
- PostgreSQL 12+
- pip (Python package manager)

## 🔧 Installation

### 1. Clone the repository
```bash
git clone <repository-url>
cd book-management-system
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Create a `.env` file in the root directory:
```env
DB_URL=postgresql://username:password@localhost:5432/book_management
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
```

### 5. Database Setup
```bash
# Run database migrations
alembic upgrade head
```

### 6. Start the application
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`

## 📚 API Documentation

### Authentication Endpoints

#### Register User
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword"
}
```

#### Login User
```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword"
}
```

### Book Management Endpoints

#### Create Book
```http
POST /api/v1/books
Authorization: Bearer <jwt-token>
Content-Type: application/json

{
  "title": "Harry Potter and the Philosopher's Stone",
  "description": "The first book in the Harry Potter series",
  "published_year": 1997,
  "author_names": ["J.K. Rowling"],
  "genres": ["Fantasy", "Fiction"]
}
```

#### Get All Books
```http
GET /api/v1/books?page=1&size=10&title=harry&author=rowling&genre=Fantasy&published_year_from=1990&published_year_to=2000&sort_by=title&sort_order=asc
```

#### Get Book by ID
```http
GET /api/v1/books/{book_id}
```

#### Update Book
```http
PUT /api/v1/books/{book_id}
Authorization: Bearer <jwt-token>
Content-Type: application/json

{
  "title": "Updated Title",
  "description": "Updated description"
}
```

#### Delete Book
```http
DELETE /api/v1/books/{book_id}
Authorization: Bearer <jwt-token>
```

#### Search Books
```http
GET /api/v1/books/search?query=harry&page=1&size=10
```

#### Bulk Upload
```http
POST /api/v1/books/bulk-upload
Authorization: Bearer <jwt-token>
Content-Type: multipart/form-data

file: <json-file>
```

### Bulk Upload JSON Format
```json
{
  "books": [
    {
      "title": "Book Title",
      "description": "Book description",
      "published_year": 2020,
      "author_names": ["Author 1", "Author 2"],
      "genres": ["Fiction", "Science"]
    }
  ]
}
```

## 🗄️ Database Schema

### Books Table
- `id` (Primary Key)
- `title` (String, Required)
- `description` (Text, Optional)
- `published_year` (Integer, Required)
- `created` (DateTime)
- `updated` (DateTime)

### Authors Table
- `id` (Primary Key)
- `name` (String, Required)
- `biography` (Text, Optional)
- `birth_date` (DateTime, Optional)
- `death_date` (DateTime, Optional)
- `nationality` (String, Optional)
- `website` (String, Optional)
- `created` (DateTime)
- `updated` (DateTime)

### Genres Table
- `id` (Primary Key)
- `name` (String, Required, Unique)
- `description` (Text, Optional)
- `created` (DateTime)
- `updated` (DateTime)

### Users Table
- `id` (Primary Key)
- `email` (String, Required, Unique)
- `password` (String, Required, Hashed)
- `created` (DateTime)
- `updated` (DateTime)

### Relationships
- **Books ↔ Authors**: Many-to-Many (book_authors table)
- **Books ↔ Genres**: Many-to-Many (book_genres table)

## 🔒 Security Features

- **JWT Authentication** - Secure token-based authentication
- **Password Hashing** - Bcrypt for secure password storage
- **Input Validation** - Comprehensive data validation with Pydantic
- **Authorization** - Protected endpoints for authenticated users only
- **SQL Injection Protection** - SQLAlchemy ORM prevents SQL injection

## 🚀 Performance Features

- **Async Operations** - All database operations are asynchronous
- **Connection Pooling** - Efficient database connection management
- **Pagination** - Large datasets are handled efficiently
- **Indexing** - Database indexes on frequently queried fields
- **Lazy Loading** - Optimized relationship loading

## 🧪 Testing

### Manual Testing with Postman

1. **Register a new user** using `/api/v1/auth/register`
2. **Login** using `/api/v1/auth/login` to get JWT token
3. **Add Authorization header** with `Bearer <token>` for protected endpoints
4. **Test all CRUD operations** on books
5. **Test search functionality** with various queries
6. **Test bulk upload** with JSON file

### Example Test Data
```json
{
  "books": [
    {
      "title": "Harry Potter and the Philosopher's Stone",
      "description": "The first book in the Harry Potter series",
      "published_year": 1997,
      "author_names": ["J.K. Rowling"],
      "genres": ["Fantasy", "Fiction"]
    },
    {
      "title": "The Lord of the Rings",
      "description": "Epic fantasy novel",
      "published_year": 1954,
      "author_names": ["J.R.R. Tolkien"],
      "genres": ["Fantasy", "Fiction"]
    }
  ]
}
```

## 📊 API Response Examples

### Successful Book Creation
```json
{
  "id": 1,
  "title": "Harry Potter and the Philosopher's Stone",
  "description": "The first book in the Harry Potter series",
  "published_year": 1997,
  "authors": [
    {
      "id": 1,
      "name": "J.K. Rowling",
      "created": "2024-01-01T00:00:00",
      "updated": "2024-01-01T00:00:00"
    }
  ],
  "genres": [
    {
      "id": 1,
      "name": "Fantasy",
      "created": "2024-01-01T00:00:00",
      "updated": "2024-01-01T00:00:00"
    }
  ],
  "created": "2024-01-01T00:00:00",
  "updated": "2024-01-01T00:00:00"
}
```

### Bulk Upload Response
```json
{
  "success_count": 5,
  "error_count": 0,
  "errors": [],
  "created_books": [...]
}
```

## 🔧 Development

### Running Migrations
```bash
# Create new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Project Structure
- **Routers** - Handle HTTP requests and responses
- **Services** - Contain business logic
- **Repository** - Handle data access
- **Models** - Define database schema
- **Schemas** - Define API request/response models
- **Middleware** - Handle cross-cutting concerns (auth)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.
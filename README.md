# 🎓 Student DB

A lightweight backend service built with **Python**, **PostgreSQL**, and **Redis** that manages student records. It demonstrates a clean separation between the database layer and the caching layer, implementing the cache-aside pattern to reduce database load on repeated reads. The project includes full CRUD support, graceful error handling for database constraint violations, and a comprehensive unit test suite.

---

## 📁 Project Structure

```
student-db/
├── app.py              # Entry point — runs CRUD demos end-to-end
├── db.py               # PostgreSQL connection (reads from .env)
├── cache.py            # Redis connection + cache helpers
├── queries.py          # All CRUD query functions with cache logic
├── tests/
│   ├── test_queries.py # Unit tests for CRUD operations
│   └── test_cache.py   # Unit tests for Redis caching behaviour
├── .env                # Environment variables 
├── .gitignore
└── requirements.txt
```

---

## ⚙️ Tech Stack

| Layer       | Technology              |
|-------------|-------------------------|
| Language    | Python 3.12             |
| Database    | PostgreSQL              |
| ORM / Driver| psycopg v3              |
| Cache       | Redis                   |
| Redis Client| redis-py                |
| Config      | python-dotenv           |
| Testing     | unittest (stdlib)       |

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone <your-repo-url>
cd student-db
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Create a `.env` file in the project root (already in `.gitignore`):

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=student_db
DB_USER=postgres
DB_PASSWORD=Post@1234

REDIS_HOST=127.0.0.1
REDIS_PORT=6379
```

### 5. Set up the PostgreSQL database

Make sure PostgreSQL is running, then create the database and tables:

```sql
CREATE DATABASE student_db;

CREATE TABLE courses (
    id   SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE students (
    id        SERIAL PRIMARY KEY,
    name      VARCHAR(100) NOT NULL,
    age       INT,
    course_id INT REFERENCES courses(id),
    email     VARCHAR(100) UNIQUE NOT NULL
);
```

Seed some sample data:

```sql
INSERT INTO courses (name) VALUES ('Math'), ('Science'), ('History');

INSERT INTO students (name, age, course_id, email) VALUES
  ('Rahul',  21, 1, 'rahul@gmail.com'),
  ('Priya',  22, 2, 'priya@gmail.com'),
  ('Anjali', 20, 3, 'anjali@gmail.com');
```

### 6. Start Redis

```bash
# macOS (Homebrew)
brew services start redis

# Linux
sudo systemctl start redis

# Windows — run Redis server directly
redis-server
```

---

## ▶️ Run the Demo

```bash
python app.py
```

This will:
- Connect to PostgreSQL and Redis
- Fetch all students (cache miss → DB → cached)
- Add, update, and delete a student
- Test duplicate email and invalid course constraints

---

## 🧪 Run Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Or using unittest directly
python -m unittest discover -s tests -v
```

### Test coverage

| Test File         | What it covers                                               |
|-------------------|--------------------------------------------------------------|
| `test_queries.py` | CRUD ops, duplicate email, invalid course FK, edge cases     |
| `test_cache.py`   | Redis ping, set/get, TTL expiry, delete, cache invalidation  |

---

## 🔑 Key Concepts Demonstrated

- **CRUD** — Create, Read, Update, Delete with `psycopg` v3
- **Cache-aside pattern** — Read from Redis first; fall back to PostgreSQL on a miss and populate cache
- **Cache invalidation** — Any write (INSERT / UPDATE / DELETE) busts the `all_students` cache key
- **Constraint handling** — `UniqueViolation` (duplicate email) and `ForeignKeyViolation` (bad `course_id`) caught and handled gracefully without crashing

---

## 📦 Dependencies

```
psycopg==3.3.8
psycopg-binary==3.3.8
python-dotenv==1.1.0
redis==8.2.0
typing_extensions==4.16.0
tzdata==2026.6
```

Install all with:

```bash
pip install -r requirements.txt
```

---

## 🔒 Security Note

> [!CAUTION]
> Never commit your `.env` file. It is already listed in `.gitignore`. Rotate credentials before pushing this project to a public repository.

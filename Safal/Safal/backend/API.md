# ResumeScreen AI - API Documentation

## Base URL

```
http://localhost:8000/api/
```

## Authentication

All API endpoints (except signup and login) require authentication via JWT tokens.

Include the token in the Authorization header:
```
Authorization: Bearer <your_access_token>
```

---

## Authentication Endpoints

### 1. User Registration (Signup)

**Endpoint:** `POST /api/auth/signup/`

**Description:** Register a new user account.

**Request Body:**
```json
{
    "email": "user@example.com",
    "full_name": "John Doe",
    "password": "securepassword123",
    "password_confirm": "securepassword123",
    "role": "recruiter",
    "company": "Acme Corp",
    "phone": "+1234567890"
}
```

**Response (201 Created):**
```json
{
    "id": 1,
    "email": "user@example.com",
    "full_name": "John Doe",
    "role": "recruiter",
    "company": "Acme Corp"
}
```

**Error Response (400 Bad Request):**
```json
{
    "success": false,
    "error": {
        "message": "Email already exists",
        "status_code": 400
    }
}
```

### 2. User Login

**Endpoint:** `POST /api/auth/login/`

**Description:** Authenticate user and receive JWT tokens.

**Request Body:**
```json
{
    "email": "user@example.com",
    "password": "securepassword123"
}
```

**Response (200 OK):**
```json
{
    "id": 1,
    "email": "user@example.com",
    "full_name": "John Doe",
    "username": "johndoe",
    "role": "recruiter",
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### 3. User Logout

**Endpoint:** `POST /api/auth/logout/`

**Description:** Logout user and blacklist refresh token.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
    "refresh_token": "your_refresh_token"
}
```

**Response (200 OK):**
```json
{
    "detail": "Successfully logged out."
}
```

### 4. Get Current User Profile

**Endpoint:** `GET /api/auth/me/`

**Description:** Get the currently authenticated user's profile.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
    "id": 1,
    "email": "user@example.com",
    "full_name": "John Doe",
    "role": "recruiter",
    "company": "Acme Corp",
    "phone": "+1234567890",
    "is_active": true,
    "date_joined": "2024-01-15T10:30:00Z"
}
```

### 5. Change Password

**Endpoint:** `POST /api/auth/change-password/`

**Description:** Change user's password.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
    "old_password": "oldpassword123",
    "new_password": "newsecurepassword123"
}
```

**Response (200 OK):**
```json
{
    "detail": "Password changed successfully."
}
```

### 6. Refresh Token

**Endpoint:** `POST /api/auth/token/refresh/`

**Description:** Refresh access token using refresh token.

**Request Body:**
```json
{
    "refresh": "your_refresh_token"
}
```

**Response (200 OK):**
```json
{
    "access": "new_access_token",
    "refresh": "new_refresh_token"
}
```

---

## Resume Screening Endpoints

### 1. Analyze Resume

**Endpoint:** `POST /api/screening/analyze/`

**Description:** Upload a resume and analyze it against a job description.

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: multipart/form-data
```

**Form Data:**
- `resume`: File (PDF, DOCX, or TXT)
- `job_description`: String (job description text)

**Response (200 OK):**
```json
{
    "match_score": 85.5,
    "skills_match_score": 90.0,
    "experience_match_score": 75.0,
    "matched_skills": ["Python", "Django", "PostgreSQL", "REST API"],
    "missing_skills": ["Docker", "AWS"],
    "extracted_info": {
        "email": "john.doe@example.com",
        "phone": "+1-234-567-8900",
        "experience_years": 5.0,
        "education": ["Bachelor of Science in Computer Science"],
        "skills": ["Python", "Django", "PostgreSQL", "REST API", "Git"]
    },
    "analysis_notes": "Strong skill match with job requirements. Experience level meets requirements. Missing some cloud technologies."
}
```

### 2. Get Screening History

**Endpoint:** `GET /api/screening/history/`

**Description:** Get screening history for the authenticated user.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
[
    {
        "id": 1,
        "resume": {
            "id": 1,
            "file_name": "john_doe_resume.pdf"
        },
        "job_description": {
            "id": 1,
            "title": "Senior Python Developer"
        },
        "match_score": 85.5,
        "skills_match_score": 90.0,
        "experience_match_score": 75.0,
        "matched_skills": ["Python", "Django", "PostgreSQL"],
        "missing_skills": ["Docker", "AWS"],
        "created_at": "2024-01-15T10:30:00Z"
    }
]
```

### 3. Manage Resumes

**Endpoint:** `GET/POST /api/screening/resumes/`

**Description:** List all resumes or upload a new one.

**GET Response (200 OK):**
```json
[
    {
        "id": 1,
        "file_name": "john_doe_resume.pdf",
        "file_type": "pdf",
        "email": "john.doe@example.com",
        "phone": "+1-234-567-8900",
        "skills": ["Python", "Django", "PostgreSQL"],
        "experience_years": 5.0,
        "education": ["Bachelor of Science in Computer Science"],
        "created_at": "2024-01-15T10:30:00Z"
    }
]
```

**POST Request (multipart/form-data):**
- `file`: File to upload

### 4. Manage Job Descriptions

**Endpoint:** `GET/POST /api/screening/jobs/`

**Description:** List all job descriptions or create a new one.

**POST Request Body:**
```json
{
    "title": "Senior Python Developer",
    "description": "We are looking for a senior Python developer...",
    "required_skills": ["Python", "Django", "PostgreSQL", "REST API"],
    "preferred_skills": ["Docker", "AWS", "React"],
    "min_experience": 3,
    "max_experience": 7,
    "education_required": "Bachelor's degree in Computer Science"
}
```

**Response (201 Created):**
```json
{
    "id": 1,
    "title": "Senior Python Developer",
    "description": "We are looking for a senior Python developer...",
    "required_skills": ["Python", "Django", "PostgreSQL", "REST API"],
    "preferred_skills": ["Docker", "AWS", "React"],
    "min_experience": 3,
    "max_experience": 7,
    "education_required": "Bachelor's degree in Computer Science",
    "created_at": "2024-01-15T10:30:00Z"
}
```

---

## Error Codes

| Code | Description |
|------|-------------|
| 400 | Bad Request - Invalid input data |
| 401 | Unauthorized - Invalid or missing token |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Resource does not exist |
| 500 | Internal Server Error |

---

## User Roles

| Role | Description |
|------|-------------|
| `recruiter` | Can upload resumes and analyze them |
| `hr_manager` | Can manage job descriptions and view all results |
| `admin` | Full access to all features |
| `viewer` | Read-only access |

---

## Supported File Formats

- PDF (`.pdf`)
- Microsoft Word (`.doc`, `.docx`)
- Plain Text (`.txt`)

**Maximum file size:** 5MB

---

## NLP Analysis Features

The resume screening system uses NLP to:

1. **Extract Information:**
   - Email addresses
   - Phone numbers
   - Years of experience
   - Education details
   - Technical skills

2. **Skill Matching:**
   - Compare resume skills with job requirements
   - Calculate match percentage
   - Identify missing skills

3. **Experience Analysis:**
   - Extract experience from resume
   - Compare with job requirements
   - Calculate experience match score

4. **Overall Scoring:**
   - Weighted combination of skill and experience scores
   - Generate analysis notes

---

## Example Usage (cURL)

### Register User
```bash
curl -X POST http://localhost:8000/api/auth/signup/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "full_name": "John Doe",
    "password": "securepassword123",
    "password_confirm": "securepassword123",
    "role": "recruiter"
  }'
```

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'
```

### Analyze Resume
```bash
curl -X POST http://localhost:8000/api/screening/analyze/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "resume=@resume.pdf" \
  -F "job_description=Looking for Python Developer with Django experience..."
```

---

## Frontend Integration

The frontend JavaScript modules provide helper functions:

```javascript
// Authentication
const token = getToken();           // Get stored token
const user = getCurrentUser();      // Get current user
const isAuth = isAuthenticated();  // Check auth status
logout();                           // Logout user

// Screening
analyzeResume();                    // Analyze uploaded resume
displayResults(data);               // Display analysis results
```

---

## Running the Server

```bash
# Navigate to backend directory
cd backend

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Start development server
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/`

---

## License

MIT License

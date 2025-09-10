# URL Shortener 🔗

A modern, full-stack URL shortening service built with FastAPI and vanilla JavaScript. Create short, trackable links with expiration dates and click analytics.
 ## Perfect for:

- Developers building URL shortening services
- Learning full-stack development with FastAPI
- Creating trackable marketing links
- Building custom link management systems

## Key Benefits:

- **Fast & Lightweight**: Built with FastAPI for high performance
- **Secure Authentication**: JWT-based user management with password recovery
- **Real-time Analytics**: Track clicks and monitor link performance
- **Flexible Expiration**: Set custom expiration dates for links
- **Modern UI**: Clean, responsive design with vanilla JavaScript
## ✨ Features

- User authentication (register, login, password reset)
- URL shortening with custom expiration dates
- Click tracking and analytics
- Real-time dashboard updates
- Email-based password recovery
- Responsive web interface
## 🛠️ Tech Stack

**Backend**: FastAPI, MongoDB, JWT Authentication, Pydantic

**Frontend**: Vanilla JavaScript, Modern CSS, HTML5

**Database**: MongoDB with Motor async driver

**Email**: SMTP integration for password resets
## Quick Start


```bash
# Clone repository
git clone <repository-url>
cd url-shortener

# Setup environment
python -m venv myenv
myenv\Scripts\activate  # Windows
pip install fastapi uvicorn motor pymongo python-jose[cryptography] passlib[bcrypt] python-multipart email-validator python-dotenv

# Configure .env file (see Requirements section)
# Start MongoDB
# Run application
uvicorn backend.app.main:app --reload --port 8000
```

Visit `http://localhost:8000` to start using the application.
## Project Structure

```
url-shortener/
├── backend/app/
│   ├── main.py          # FastAPI application entry point
│   ├── auth.py          # Authentication routes
│   ├── urls.py          # URL shortening logic
│   ├── db.py            # Database connections
│   ├── schemas.py       # Data models
│   └── config.py        # Configuration
├── frontend/
│   ├── index.html       # Login/Register page
│   ├── dashboard.html   # Main dashboard
│   └── static/
│       ├── app.js       # JavaScript functionality
│       └── styles.css   # Styling
└── .env                 # Environment variables
```
## 🔧 Key Components

- **Authentication System**: JWT-based with email verification
- **URL Shortener**: Random code generation with collision detection
- **Analytics Engine**: Click tracking and expiration management
- **Email Service**: SMTP integration for password resets
- **Dashboard**: Real-time link management interface
## 🌐 Main Endpoints


- `POST /auth/register` - User registration
- `POST /auth/login` - User authentication
- `POST /shorten` - Create short URL
- `GET /my` - List user URLs
- `GET /s/{code}` - Redirect to original URL
- `DELETE /{id}` - Delete URL
 ## Requirements

- Python 3.8+
- MongoDB (local or Atlas)
- SMTP server access


**Environment Variables (.env):**
```env
MONGO_URL=mongodb://localhost:27017
MONGO_DB_NAME=url_shortener
JWT_SECRET=your-secret-key
BASE_SHORT_URL=http://localhost:8000/s
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-app-password
```

## 🚨 Troubleshooting


**Common Issues:**
- **MongoDB Connection**: Ensure MongoDB is running on port 27017
- **Email Not Sending**: Check SMTP credentials and app password
- **Port Already in Use**: Change port with `--port 8001`

## License
This project is open source and available under the MIT License.

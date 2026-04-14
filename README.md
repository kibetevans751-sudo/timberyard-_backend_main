# Timber Yard Backend API

A comprehensive Django REST API for the Timber Yard marketplace - connecting timber sellers and buyers in Baraton Center.

## 🌟 Features

- **User Authentication**: JWT-based authentication with seller/buyer roles
- **Timber Listings**: Full CRUD operations for timber products
- **Order Management**: Complete order processing workflow
- **Real-time Chat**: Messaging between buyers and sellers
- **M-PESA Integration**: Secure mobile money payments via Daraja API
- **Analytics Dashboard**: Sales insights and market trends
- **Search & Filters**: Advanced product search and filtering
- **Reviews & Ratings**: User feedback system
- **Firebase Integration**: Cloud storage and push notifications

## 🛠️ Technology Stack

- **Framework**: Django 4.2 + Django REST Framework
- **Database**: MongoDB (via Djongo)
- **Authentication**: JWT (Simple JWT)
- **Payment**: M-PESA Daraja API
- **Cloud Services**: Firebase Admin SDK
- **Image Processing**: Pillow

## 📋 Prerequisites

- Python 3.8+
- MongoDB 4.4+
- pip (Python package manager)
- Virtual environment (recommended)

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
cd timber_yard_backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Update the `.env` file with your credentials:
```env
SECRET_KEY=your_secret_key
DEBUG=True

# MongoDB
MONGO_DB_NAME=timber_yard_db
MONGO_HOST=localhost
MONGO_PORT=27017

# Firebase
FIREBASE_API_KEY=your_api_key
FIREBASE_PROJECT_ID=your_project_id

# M-PESA
MPESA_CONSUMER_KEY=your_consumer_key
MPESA_CONSUMER_SECRET=your_consumer_secret
MPESA_SHORTCODE=174379
MPESA_PASSKEY=your_passkey
```

### 5. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser
```bash
python manage.py createsuperuser
```

### 7. Create Required Directories
```bash
mkdir -p media/timber_images media/profiles logs
```

### 8. Run Development Server
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/swagger/
- **ReDoc**: http://localhost:8000/redoc/

## 🔑 API Endpoints

### Authentication
```
POST   /api/auth/register/          - Register new user
POST   /api/auth/login/             - User login
POST   /api/auth/logout/            - User logout
GET    /api/auth/me/                - Get current user
PATCH  /api/auth/me/                - Update profile
POST   /api/auth/change-password/   - Change password
POST   /api/auth/token/refresh/     - Refresh access token
```

### Timber Listings
```
GET    /api/timber/                 - List all timber
POST   /api/timber/create/          - Create listing (seller)
GET    /api/timber/<id>/            - Get timber details
PATCH  /api/timber/<id>/update/     - Update listing (owner)
DELETE /api/timber/<id>/delete/     - Delete listing (owner)
GET    /api/timber/my-listings/     - Get my listings
POST   /api/timber/<id>/favorite/   - Toggle favorite
GET    /api/timber/favorites/       - Get favorites
POST   /api/timber/<id>/reviews/    - Create review
```

### Orders
```
GET    /api/orders/                 - List orders
POST   /api/orders/create/          - Create order
GET    /api/orders/<id>/            - Get order details
PATCH  /api/orders/<id>/status/     - Update status (seller)
POST   /api/orders/<id>/cancel/     - Cancel order (buyer)
```

### Chat
```
GET    /api/chat/conversations/                          - List conversations
POST   /api/chat/conversations/create/                   - Create conversation
GET    /api/chat/conversations/<id>/                     - Get conversation
GET    /api/chat/conversations/<id>/messages/            - List messages
POST   /api/chat/conversations/<id>/messages/send/       - Send message
```

### Payments
```
POST   /api/payments/initiate/      - Initiate M-PESA payment
POST   /api/payments/callback/      - M-PESA callback (webhook)
GET    /api/payments/status/<id>/   - Check payment status
```

### Analytics
```
GET    /api/analytics/dashboard/    - Dashboard statistics
GET    /api/analytics/market-insights/ - Market insights
```

## 🔐 Authentication

The API uses JWT (JSON Web Tokens) for authentication.

### Getting a Token
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password123"}'
```

### Using the Token
```bash
curl -X GET http://localhost:8000/api/timber/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## 📱 M-PESA Integration

### Testing STK Push (Sandbox)

1. Use test credentials from [Daraja Portal](https://developer.safaricom.co.ke/)
2. Test phone numbers: Start with 254...
3. Test PIN: 1234 (sandbox)

### Production Setup

1. Get production credentials from Safaricom
2. Update `.env` with production keys
3. Set `MPESA_ENVIRONMENT=production`
4. Configure callback URL (must be HTTPS)

## 🗄️ Database

### MongoDB Collections

- `users` - User accounts
- `user_profiles` - Extended profiles
- `timber_products` - Timber listings
- `timber_categories` - Product categories
- `timber_images` - Product images
- `orders` - Purchase orders
- `conversations` - Chat conversations
- `messages` - Chat messages

### Backup Database
```bash
mongodump --db timber_yard_db --out backup/
```

### Restore Database
```bash
mongorestore --db timber_yard_db backup/timber_yard_db/
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_auth.py

# Run with coverage
pytest --cov=apps
```

## 📦 Deployment

### Using Gunicorn
```bash
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

### Using Docker
```bash
docker build -t timber-yard-backend .
docker run -p 8000:8000 timber-yard-backend
```

## 🔧 Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| SECRET_KEY | Django secret key | Yes |
| DEBUG | Debug mode | Yes |
| MONGO_HOST | MongoDB host | Yes |
| MONGO_DB_NAME | Database name | Yes |
| MPESA_CONSUMER_KEY | M-PESA API key | Yes |
| MPESA_CONSUMER_SECRET | M-PESA secret | Yes |
| FIREBASE_PROJECT_ID | Firebase project | No |
| EMAIL_HOST_USER | Email for notifications | No |

## 📝 Logging

Logs are stored in:
- `logs/timber_yard.log` - Application logs
- Console output (development)

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📄 License

Proprietary - Timber Yard © 2026

## 👥 Support

- Email: support@timberyard.com
- Documentation: http://docs.timberyard.com
- Issues: GitHub Issues

## 🎯 Roadmap

- [ ] Real-time notifications via WebSockets
- [ ] Advanced analytics and reporting
- [ ] Multi-language support
- [ ] Delivery tracking integration
- [ ] Escrow payment system
- [ ] AI-powered price recommendations

## ⚙️ Production Checklist

- [ ] Set `DEBUG=False`
- [ ] Configure proper `SECRET_KEY`
- [ ] Set up HTTPS
- [ ] Configure CORS properly
- [ ] Set up proper logging
- [ ] Configure static/media files serving
- [ ] Set up database backups
- [ ] Configure monitoring (Sentry, etc.)
- [ ] Enable rate limiting
- [ ] Set up CI/CD pipeline

---

**Built with ❤️ for Baraton Center Timber Industry**

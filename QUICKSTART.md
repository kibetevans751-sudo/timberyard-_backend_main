# Timber Yard Backend - Quick Start Guide

## 🎯 What is Timber Yard?

Timber Yard is a comprehensive digital marketplace connecting timber sellers and buyers in Baraton Center, Kenya. The platform enables:
- **Sellers**: List timber products, manage inventory, process orders
- **Buyers**: Browse listings, place orders, make secure payments
- **Both**: Real-time chat, reviews, market insights

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Start MongoDB
```bash
# Using Docker
docker run -d -p 27017:27017 --name timber_mongo mongo:6.0

# OR start your local MongoDB
mongod
```

### Step 2: Set Up Backend
```bash
cd timber_yard_backend
bash setup.sh
```

### Step 3: Start Server
```bash
python manage.py runserver
```

✅ **Done!** API is running at http://localhost:8000

---

## 📱 Test the API

### 1. Register a Seller
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "seller@test.com",
    "username": "seller1",
    "password": "Pass123!",
    "password_confirm": "Pass123!",
    "phone_number": "+254712345678",
    "first_name": "John",
    "last_name": "Doe",
    "user_type": "seller"
  }'
```

### 2. Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "seller@test.com",
    "password": "Pass123!"
  }'
```

Copy the `access` token from response.

### 3. Create Timber Listing
```bash
curl -X POST http://localhost:8000/api/timber/create/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "title": "Premium Oak Wood",
    "wood_type": "Oak",
    "description": "High quality oak",
    "length": 2.5,
    "width": 0.3,
    "thickness": 0.05,
    "quantity": 100,
    "unit": "pieces",
    "price_per_unit": 500,
    "location": "Baraton Center"
  }'
```

---

## 🔑 Key Features

### 1. User Management
- JWT authentication
- Seller/Buyer roles
- Profile management
- Email verification

### 2. Timber Listings
- Full CRUD operations
- Image uploads
- Search & filters
- Favorites/Wishlist
- Reviews & ratings

### 3. Order Management
- Order creation
- Status tracking
- Order history
- Cancel orders

### 4. Real-time Chat
- Direct messaging
- Offer negotiations
- File attachments
- Read receipts

### 5. M-PESA Payments
- STK Push integration
- Payment callbacks
- Transaction tracking
- Payment verification

### 6. Analytics
- Sales dashboard
- Market insights
- Price trends
- Performance metrics

---

## 📊 API Endpoints Summary

| Module | Endpoints | Description |
|--------|-----------|-------------|
| Auth | 7 endpoints | Registration, login, profile |
| Timber | 10 endpoints | CRUD, search, favorites |
| Orders | 5 endpoints | Create, list, update status |
| Chat | 5 endpoints | Conversations, messages |
| Payments | 3 endpoints | M-PESA integration |
| Analytics | 2 endpoints | Dashboard, insights |

**Total: 32+ API endpoints**

---

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific tests
pytest tests/test_auth.py
pytest tests/test_timber.py

# With coverage
pytest --cov=apps --cov-report=html
```

---

## 📱 M-PESA Testing (Sandbox)

### Get Test Credentials
1. Visit https://developer.safaricom.co.ke/
2. Create app and get credentials
3. Update `.env` file

### Test Payment Flow
```python
# 1. Create order
# 2. Initiate payment
POST /api/payments/initiate/
{
  "order_id": 1,
  "phone_number": "254712345678"
}

# 3. Enter PIN: 1234 (sandbox)
# 4. Check payment status
GET /api/payments/status/1/
```

---

## 🐳 Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

---

## 🔧 Common Issues & Solutions

### Issue: MongoDB Connection Failed
**Solution:**
```bash
# Check if MongoDB is running
sudo systemctl status mongod

# Start MongoDB
sudo systemctl start mongod
```

### Issue: Module Not Found
**Solution:**
```bash
# Activate virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: Migration Errors
**Solution:**
```bash
# Reset migrations
python manage.py migrate --fake
python manage.py makemigrations
python manage.py migrate
```

---

## 📚 Additional Resources

- **API Docs**: http://localhost:8000/swagger/
- **Admin Panel**: http://localhost:8000/admin/
- **Daraja API**: https://developer.safaricom.co.ke/docs
- **Django Docs**: https://docs.djangoproject.com/

---

## 🎓 Next Steps

1. ✅ Complete backend setup
2. 🎨 Set up Flutter frontend
3. 🔥 Configure Firebase
4. 💳 Set up M-PESA production
5. 🚀 Deploy to production

---

## 📞 Support

For issues or questions:
- Email: support@timberyard.com
- GitHub Issues: [Create Issue]
- Documentation: [Full Docs]

---

**Happy Coding! 🌲**

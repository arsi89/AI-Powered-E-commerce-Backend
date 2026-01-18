# AI-Powered E-commerce Backend API

A modern, scalable e-commerce backend built with **FastAPI**, **MongoDB**, **Celery**, and **OpenAI integration**. This project demonstrates advanced features including async operations, background task processing, workflow automation, and AI-powered capabilities.

## 🌟 Features

- **Product Management** - CRUD operations for products with inventory tracking
- **Order Processing** - Complete order lifecycle management with status tracking
- **AI Integration** - OpenAI-powered product analysis and recommendations
- **Background Tasks** - Celery-based task queue for async operations
- **Scheduled Jobs** - Periodic tasks like inventory checks and order processing
- **Workflow Engine** - Configurable workflow automation and execution tracking
- **Real-time Monitoring** - Flower dashboard for Celery task monitoring
- **Async Database** - Motor for non-blocking MongoDB operations
- **Caching** - Redis integration for performance optimization

## 🛠️ Tech Stack

- **Framework**: FastAPI
- **Database**: MongoDB (with Motor async driver)
- **Task Queue**: Celery + Redis
- **ORM**: Beanie (MongoDB ODM)
- **AI**: OpenAI API
- **API Documentation**: Swagger/OpenAPI
- **Server**: Uvicorn

## 📋 Prerequisites

- Python 3.8+
- MongoDB
- Redis
- OpenAI API Key

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd ecommerce-backend
```

### 2. Set Up Environment Variables

Create a `.env` file in the root directory:

```env
# MongoDB
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/?appName=YourApp

# Redis
REDIS_URL=redis://localhost:6379/0

# OpenAI
OPENAI_API_KEY=sk_test_your_api_key_here
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Initialize Database Indexes

```bash
python -m app.utils.setup_indexes
```

## 📁 Project Structure

```
ecommerce-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── celery_app.py          # Celery configuration
│   ├── database.py            # MongoDB connection and initialization
│   ├── config/
│   │   └── logging.py         # Logging configuration
│   ├── middleware/
│   │   ├── cache.py           # Caching middleware
│   │   └── logging.py         # Request/response logging
│   ├── models/
│   │   ├── product.py         # Product data model
│   │   ├── order.py           # Order data model
│   │   └── workflow.py        # Workflow data model
│   ├── routes/
│   │   ├── products.py        # Product endpoints
│   │   ├── orders.py          # Order endpoints
│   │   ├── ai.py              # AI integration endpoints
│   │   ├── tasks.py           # Task management endpoints
│   │   └── workflows.py       # Workflow endpoints
│   ├── schemas/
│   │   ├── product.py         # Product validation schemas
│   │   ├── order.py           # Order validation schemas
│   │   ├── ai_schemas.py      # AI request/response schemas
│   │   └── workflow_schemas.py # Workflow schemas
│   ├── services/
│   │   ├── ai_service.py      # OpenAI integration logic
│   │   └── workflow_engine.py # Workflow execution engine
│   ├── tasks/
│   │   ├── order_tasks.py     # Order processing tasks
│   │   ├── inventory_tasks.py # Inventory management tasks
│   │   └── analytics_tasks.py # Analytics and reporting tasks
│   ├── utils/
│   │   └── setup_indexes.py   # Database index setup
│   └── tests/
│       └── test_complete_system.py # Integration tests
├── requirements.txt            # Python dependencies
├── commands.txt               # Quick reference commands
└── README.md                  # This file
```

## 🏃 Running the Application

### Start the API Server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

**API Documentation**:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Start Celery Worker

In a separate terminal:

```bash
celery -A app.celery_app worker --loglevel=info
```

### Start Celery Beat Scheduler

In another terminal:

```bash
celery -A app.celery_app beat --loglevel=info
```

### Monitor Tasks with Flower

In another terminal:

```bash
celery -A app.celery_app flower
```

Flower dashboard available at `http://localhost:5555`

## 🔌 API Endpoints

### Products
- `GET /api/products` - List all products
- `POST /api/products` - Create a new product
- `GET /api/products/{id}` - Get product details
- `PUT /api/products/{id}` - Update a product
- `DELETE /api/products/{id}` - Delete a product

### Orders
- `GET /api/orders` - List all orders
- `POST /api/orders` - Create a new order
- `GET /api/orders/{id}` - Get order details
- `PUT /api/orders/{id}` - Update an order
- `DELETE /api/orders/{id}` - Cancel an order

### AI
- `POST /api/ai/analyze` - Analyze product with AI
- `POST /api/ai/recommend` - Get AI recommendations
- `POST /api/ai/generate-description` - Generate product description

### Tasks
- `GET /api/tasks` - List background tasks
- `GET /api/tasks/{id}` - Get task status
- `POST /api/tasks/{id}/retry` - Retry a failed task

### Workflows
- `GET /api/workflows` - List workflows
- `POST /api/workflows` - Create a workflow
- `POST /api/workflows/{id}/execute` - Execute a workflow
- `GET /api/workflows/{id}/executions` - Get workflow execution history

## 🔄 Background Tasks

The application includes automated background tasks:

| Task | Schedule | Description |
|------|----------|-------------|
| `check_low_stock_task` | Hourly | Checks and alerts on low inventory |
| `process_pending_orders_task` | Every 15 minutes | Processes orders awaiting fulfillment |
| `update_demand_predictions_task` | Daily | Updates ML-based demand forecasts |
| `sync_external_data_task` | Every 6 hours | Syncs data with external systems |

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest tests/test_complete_system.py -v

# Run specific test
pytest tests/test_complete_system.py::test_create_order -v

# Run with detailed output
pytest tests/test_complete_system.py -v -s
```

## 🔧 Configuration

### Celery Configuration

Tasks are configured in `app/celery_app.py`:
- Serializer: JSON
- Time limit: 5 minutes per task
- Broker: Redis
- Backend: Redis

### Database Configuration

MongoDB models are initialized in `app/database.py`. Supported models:
- `Product`
- `Order`
- `Workflow`
- `WorkflowExecution`

### Logging

Logging is configured in `app/config/logging.py` with:
- File logging
- Console output
- Request/response tracking

## 📊 Health Check

Check API health:

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "database": "connected",
  "ai": "enabled"
}
```

## 🚨 Troubleshooting

### Redis Connection Error
```bash
# Make sure Redis is running
redis-cli ping
# Should respond: PONG
```

### MongoDB Connection Error
- Verify `MONGODB_URL` in `.env` file
- Check IP whitelist in MongoDB Atlas
- Ensure network connectivity

### Celery Tasks Not Running
```bash
# Clear Redis cache
redis-cli FLUSHALL

# Restart Celery worker
celery -A app.celery_app worker --loglevel=info
```

### OpenAI API Errors
- Verify `OPENAI_API_KEY` is set correctly
- Check API key has sufficient credits
- Review rate limits in OpenAI dashboard

## 🌐 Environment Variables Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `MONGODB_URL` | - | MongoDB connection string |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection string |
| `OPENAI_API_KEY` | - | OpenAI API key for AI features |
| `LOG_LEVEL` | `INFO` | Logging level |

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues and questions, please open an issue on GitHub or contact the development team.

---

**Last Updated**: January 2026
**Version**: 2.0.0

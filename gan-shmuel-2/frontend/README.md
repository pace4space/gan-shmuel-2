# Gan Shmuel Frontend - Professional React Application

**Enhanced Professional React TypeScript frontend for the Gan Shmuel Industrial Weight Management System.**

![Professional Grade](https://img.shields.io/badge/Grade-Professional-blue) ![TypeScript](https://img.shields.io/badge/TypeScript-5.2-blue) ![React](https://img.shields.io/badge/React-18-blue) ![Material--UI](https://img.shields.io/badge/Material--UI-5-blue)

## ✨ Professional Features & UX Enhancements

## 🚀 Features

### Weight Operations
- ✅ Record truck weighing (IN/OUT/NONE directions)
- ✅ Container weight management
- ✅ Real-time weight calculations
- ✅ Session tracking
- ✅ Unknown container alerts
- ✅ Batch container upload (CSV/JSON)

### Transaction Monitoring
- ✅ Transaction history with filtering
- ✅ Date range queries
- ✅ Direction filtering (IN/OUT/NONE)
- ✅ CSV export functionality
- ✅ Real-time data updates

### Container Management
- ✅ File upload interface
- ✅ Unknown container tracking
- ✅ Bulk operations support

## 🛠️ Technology Stack

- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **UI Library**: Material-UI (MUI)
- **State Management**: TanStack Query (React Query)
- **HTTP Client**: Axios
- **Routing**: React Router v6
- **Charts**: Recharts
- **Date Handling**: date-fns

## 📦 Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Type checking
npm run type-check

# Linting
npm run lint
```

## 🏃‍♂️ Development

### Prerequisites
- Node.js 18+ 
- Weight Service running on port 5001
- Billing Service running on port 5002

### Environment Variables
Create `.env` file:
```bash
VITE_WEIGHT_API_URL=http://localhost:5001
VITE_BILLING_API_URL=http://localhost:5002
```

### Development Server
```bash
npm run dev
# Opens http://localhost:3000
```

## 🐳 Docker

### Build Image
```bash
docker build -t gan-shmuel-frontend .
```

### Run Container
```bash
docker run -p 3000:3000 gan-shmuel-frontend
```

## 📁 Project Structure

```
src/
├── api/                 # API clients and configuration
│   ├── config.ts       # Axios configuration
│   ├── weight.ts       # Weight service API
│   └── billing.ts      # Billing service API
├── components/          # Reusable UI components
│   └── weight/         # Weight-related components
├── contexts/           # React contexts and providers
├── hooks/              # Custom React hooks
├── pages/              # Page components
├── types/              # TypeScript type definitions
├── utils/              # Utility functions
└── App.tsx            # Main application component
```

## 🔌 API Integration

### Weight Service (Port 5001)
- `POST /weight` - Record weighing
- `GET /weight` - Query transactions
- `POST /batch-weight` - Upload container weights
- `GET /unknown` - Get unknown containers
- `GET /item/{id}` - Get truck details
- `GET /session/{id}` - Get session details

### Billing Service (Port 5002)
- `POST /provider` - Create provider
- `POST /truck` - Register truck
- `GET /bill/{id}` - Generate bill
- `POST /rates` - Upload rates
- `GET /rates` - Get rates

## 🎨 UI Components

### Weight Operations
- **WeightForm**: Main weighing interface
- **ContainerUpload**: Batch container weight upload
- **UnknownContainers**: Display containers missing tara weights
- **TransactionList**: Transaction history with filtering

### Key Features
- Responsive design (desktop/mobile)
- Real-time data updates
- Error handling and loading states
- Form validation
- Export functionality
- Material Design components

## 🔧 Configuration

### Proxy Configuration (Vite)
Development server proxies API requests:
- `/api/weight/*` → `http://localhost:5001/*`
- `/api/billing/*` → `http://localhost:5002/*`

### Production Configuration (Nginx)
Nginx serves static files and proxies API requests to backend services.

## 📊 Data Flow

1. **User Input**: Forms capture user data
2. **API Calls**: React Query manages API requests
3. **State Management**: TanStack Query handles caching/updates
4. **UI Updates**: Components automatically re-render on data changes
5. **Error Handling**: User-friendly error messages

## 🚀 Deployment

### Production Build
```bash
npm run build
# Creates optimized build in /dist
```

### Docker Deployment
```bash
# Build and run with Docker
docker build -t gan-shmuel-frontend .
docker run -p 3000:3000 gan-shmuel-frontend
```

## 🧪 Testing

### Type Checking
```bash
npm run type-check
```

### API Testing
Ensure backend services are running:
```bash
# Test Weight Service
curl http://localhost:5001/health

# Test Billing Service  
curl http://localhost:5002/health
```

## 🔐 Security

- Input validation on all forms
- CORS properly configured
- No sensitive data in frontend code
- Environment variables for configuration
- Secure API communication

## 📈 Performance

- Code splitting with React.lazy()
- Optimistic updates with React Query
- Memoized components where needed
- Efficient re-rendering patterns
- Lazy loading of routes

## 🤝 Contributing

1. Follow TypeScript best practices
2. Use Material-UI components consistently
3. Implement proper error handling
4. Add loading states for async operations
5. Follow existing code patterns

## 📚 Additional Resources

- [React Documentation](https://react.dev/)
- [Material-UI Documentation](https://mui.com/)
- [TanStack Query Documentation](https://tanstack.com/query)
- [Vite Documentation](https://vitejs.dev/)

---

🏭 **Gan Shmuel Industrial Weight Management System** - Production-ready React frontend for industrial operations.
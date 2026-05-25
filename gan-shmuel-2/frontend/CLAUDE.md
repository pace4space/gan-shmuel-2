# Frontend - CLAUDE.md

React TypeScript application with Material-UI for the Gan Shmuel Weight Management System.

## Development Setup

```bash
# Install dependencies
npm install

# Start development server (port 3000)
npm run dev

# Application available at: http://localhost:3000
```

## Building and Testing

```bash
# Production build
npm run build

# TypeScript checking
npm run type-check

# ESLint
npm run lint

# Run Vitest tests
npm run test

# Run tests with coverage
npm run test:coverage
```

## Docker

```bash
# Build image
docker build -t gan-shmuel-frontend .

# Run container
docker run -p 3000:3000 gan-shmuel-frontend
```

## Architecture

### Frontend Architecture
- **React 18** with TypeScript and Vite build system
- **Material-UI (MUI)** for consistent design system
- **TanStack Query** for API state management, caching, and optimistic updates
- **React Router v6** for client-side routing
- Modular component structure organized by feature

### Component Structure
```
src/
├── components/
│   ├── weight/      # Weight service related components
│   ├── billing/     # Billing service related components
│   └── shift/       # Shift service related components
├── hooks/           # Custom React hooks
├── services/        # API service functions
├── types/           # TypeScript type definitions
└── utils/           # Utility functions
```

## Key Features

### State Management
- **TanStack Query** for server state management
- Automatic caching and background updates
- Optimistic updates for better UX
- Error handling and retry logic

### UI Components
- **Material-UI (MUI)** for consistent design
- Responsive design patterns
- Accessible components
- Theme customization

### Routing
- **React Router v6** for client-side routing
- Protected routes for authentication
- Dynamic route parameters
- Nested routing for complex layouts

## Testing Strategy

### Frontend Testing
- **Vitest** as test runner with Jest-compatible API
- **React Testing Library** for component testing
- **MSW (Mock Service Worker)** for API mocking
- **Coverage reporting** with v8 coverage

### Development Workflow
- **TypeScript strict mode** for type safety
- **ESLint** for code quality enforcement
- **Hot module replacement** for fast development
- **Source maps** for debugging

## Integration Points

### API Communication
Communicates with all backend services:
- **Weight Service**: `/weight`, `/batch`, `/query` endpoints
- **Billing Service**: `/bills`, `/providers`, `/trucks`, `/rates` endpoints  
- **Shift Service**: `/shifts`, `/operators` endpoints

### Service Integration
- RESTful API calls with error handling
- Loading states and user feedback
- Real-time data updates where applicable
- Offline capability considerations

## Important Implementation Notes

- **CORS Configuration**: Properly configured for frontend-backend communication
- **Error Handling**: Comprehensive error boundaries and user feedback
- **Performance**: Code splitting and lazy loading for optimal bundle size
- **Accessibility**: WCAG compliant components and navigation
- **Responsive Design**: Mobile-first approach with breakpoint management
- **Type Safety**: Full TypeScript integration with strict mode
- **Testing**: Comprehensive test coverage for components and utilities

## Service Details
- **Port**: 3000
- **Build Tool**: Vite
- **Package Manager**: npm
- **Framework**: React 18 + TypeScript
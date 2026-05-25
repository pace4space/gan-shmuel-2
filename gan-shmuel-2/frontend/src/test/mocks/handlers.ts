import { http, HttpResponse } from 'msw';
import { 
  Provider, 
  Truck, 
  TruckDetails, 
  Rate, 
  Bill, 
  BillingHealthResponse 
} from '@/types/billing';
import { WeightResponse, SessionInfo, ContainerInfo, WeightHealthResponse } from '@/types/weight';
import { ShiftHealthResponse } from '@/types/shift';

// Mock data
export const mockProviders: Provider[] = [
  { id: 10001, name: 'Test Provider 1', contact_info: 'contact1@test.com' },
  { id: 10002, name: 'Test Provider 2', contact_info: 'contact2@test.com' },
];

export const mockTrucks: Truck[] = [
  { id: 'TR001', provider_id: 10001 },
  { id: 'TR002', provider_id: 10002 },
];

export const mockRates: Rate[] = [
  { product_id: 'APPLES', rate: 150, scope: 'global' },
  { product_id: 'ORANGES', rate: 120, scope: 'provider' },
];

export const mockBill: Bill = {
  id: 10001,
  name: 'Test Provider 1',
  total: 50000,
  products: [
    { product: 'APPLES', amount: 1000, rate: 150, pay: 15000 },
    { product: 'ORANGES', amount: 2000, rate: 120, pay: 24000 },
  ],
};

export const mockWeightResponses: WeightResponse[] = [
  {
    id: 'TXN001',
    truck: 'TR001',
    bruto: 25000,
    truck_tara: 15000,
    neto: 10000,
    direction: 'out',
    timestamp: '2024-01-15T10:30:00',
    containers: ['C001', 'C002'],
    produce: 'APPLES',
  },
];

export const mockSessions: SessionInfo[] = [
  {
    id: 'session1',
    truck: 'TR001',
    bruto: 25000,
    truck_tara: 15000,
    neto: 10000,
    containers: ['C001', 'C002'],
    produce: 'APPLES',
    created_at: '2024-01-15T10:30:00',
  },
];

export const mockContainers: ContainerInfo[] = [
  { id: 'C999', weight: 500, unit: 'kg' },
  { id: 'C998', weight: 750, unit: 'kg' },
];

// Billing API handlers
export const billingHandlers = [
  // Providers
  http.post('/api/billing/provider', async ({ request }) => {
    const newProvider = await request.json() as { name: string; contact_info?: string };
    const provider: Provider = {
      id: Math.floor(Math.random() * 10000) + 10000,
      ...newProvider,
    };
    return HttpResponse.json(provider);
  }),

  http.put('/api/billing/provider/:id', async ({ request, params }) => {
    const updatedData = await request.json() as { name: string; contact_info?: string };
    const id = Number(params.id);
    const provider: Provider = { id, ...updatedData };
    return HttpResponse.json(provider);
  }),

  // Rates
  http.post('/api/billing/rates', async () => {
    return HttpResponse.json({ message: 'Rates uploaded successfully' });
  }),

  http.get('/api/billing/rates', () => {
    return HttpResponse.json(mockRates);
  }),

  // Trucks
  http.post('/api/billing/truck', async ({ request }) => {
    const newTruck = await request.json() as { id: string; provider_id: number };
    return HttpResponse.json(newTruck);
  }),

  http.put('/api/billing/truck/:id', async ({ request, params }) => {
    const updatedData = await request.json() as { provider_id: number };
    const truck: Truck = { id: params.id as string, ...updatedData };
    return HttpResponse.json(truck);
  }),

  http.get('/api/billing/truck/:id', ({ params }) => {
    const truckDetails: TruckDetails = {
      id: params.id as string,
      provider_id: 10001,
      sessions: ['session1', 'session2'],
    };
    return HttpResponse.json(truckDetails);
  }),

  // Bills
  http.get('/api/billing/bill/:providerId', ({ params }) => {
    // Simulate different responses based on provider ID
    if (params.providerId === '99999') {
      return new HttpResponse(null, { 
        status: 404,
        statusText: 'Provider not found'
      });
    }
    
    return HttpResponse.json(mockBill);
  }),

  // Health check
  http.get('/api/billing/health', () => {
    const response: BillingHealthResponse = { 
      status: 'healthy',
      service: 'billing-service',
      version: '1.0.0'
    };
    return HttpResponse.json(response);
  }),
];

// Weight API handlers
export const weightHandlers = [
  // Weight transactions
  http.post('/api/weight/weight', async ({ request }) => {
    const data = await request.json() as any;
    const transaction: WeightResponse = {
      id: `TXN${Date.now()}`,
      truck: data.truck,
      bruto: data.weight || 0,
      truck_tara: data.truck_tara,
      neto: data.neto,
      direction: data.direction,
      timestamp: new Date().toISOString(),
      containers: data.containers ? data.containers.split(',') : [],
      produce: data.produce,
    };
    return HttpResponse.json(transaction);
  }),

  http.get('/api/weight/sessions', () => {
    return HttpResponse.json(mockSessions);
  }),

  http.get('/api/weight/truck/:truckId', ({ params }) => {
    const truckInfo = {
      id: params.truckId,
      tara: 15000,
      sessions: ['session1', 'session2'],
    };
    return HttpResponse.json(truckInfo);
  }),

  // Containers
  http.post('/api/weight/containers', async () => {
    return HttpResponse.json({ message: 'Containers uploaded successfully' });
  }),

  http.get('/api/weight/containers/unknown', () => {
    return HttpResponse.json(mockContainers);
  }),

  // Health check
  http.get('/api/weight/health', () => {
    const response: WeightHealthResponse = { 
      status: 'healthy',
      service: 'weight-service-v2',
      version: '2.1.0',
      database: 'connected'
    };
    return HttpResponse.json(response);
  }),
];

// Shift API handlers
export const shiftHandlers = [
  // Health check
  http.get('/api/shift/health', () => {
    const response: ShiftHealthResponse = { 
      status: 'healthy',
      service: 'shift-service',
      version: '1.0.1'
    };
    return HttpResponse.json(response);
  }),
];

export const handlers = [...billingHandlers, ...weightHandlers, ...shiftHandlers];
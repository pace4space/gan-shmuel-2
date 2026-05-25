import axios from 'axios';

export const API_BASE_URLS = {
  weight: import.meta.env.VITE_WEIGHT_API_URL || '/api/weight',
  billing: import.meta.env.VITE_BILLING_API_URL || '/api/billing',
  shift: import.meta.env.VITE_SHIFT_API_URL || '/api/shift',
  registration: import.meta.env.VITE_REGISTRATION_API_URL || '/api/providers',
};

export const weightAPI = axios.create({
  baseURL: API_BASE_URLS.weight,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const billingAPI = axios.create({
  baseURL: API_BASE_URLS.billing,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const shiftAPI = axios.create({
  baseURL: API_BASE_URLS.shift,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

weightAPI.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('Weight API Error:', error);
    return Promise.reject(error);
  }
);

billingAPI.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('Billing API Error:', error);
    return Promise.reject(error);
  }
);

shiftAPI.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('Shift API Error:', error);
    return Promise.reject(error);
  }
);

export const registrationAPI = axios.create({
  baseURL: API_BASE_URLS.registration,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

registrationAPI.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('Registration API Error:', error);
    return Promise.reject(error);
  }
);
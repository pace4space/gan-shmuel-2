export const formatDateForAPI = (date: Date): string => {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  const hours = String(date.getHours()).padStart(2, '0');
  const minutes = String(date.getMinutes()).padStart(2, '0');
  const seconds = String(date.getSeconds()).padStart(2, '0');
  
  return `${year}${month}${day}${hours}${minutes}${seconds}`;
};

export const parseAPIDate = (apiDate: string): Date => {
  if (apiDate.length !== 14) {
    throw new Error('Invalid API date format. Expected: yyyymmddhhmmss');
  }
  
  const year = parseInt(apiDate.substring(0, 4));
  const month = parseInt(apiDate.substring(4, 6)) - 1;
  const day = parseInt(apiDate.substring(6, 8));
  const hours = parseInt(apiDate.substring(8, 10));
  const minutes = parseInt(apiDate.substring(10, 12));
  const seconds = parseInt(apiDate.substring(12, 14));
  
  return new Date(year, month, day, hours, minutes, seconds);
};

export const formatDisplayDate = (date: Date): string => {
  return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
};

export const getStartOfMonth = (): Date => {
  const now = new Date();
  return new Date(now.getFullYear(), now.getMonth(), 1);
};

export const getEndOfDay = (date?: Date): Date => {
  const target = date || new Date();
  return new Date(target.getFullYear(), target.getMonth(), target.getDate(), 23, 59, 59);
};
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import {
  formatDateForAPI,
  parseAPIDate,
  formatDisplayDate,
  getStartOfMonth,
  getEndOfDay,
} from '../datetime';

describe('DateTime Utils', () => {
  // Mock Date.now() for consistent testing
  const mockDate = new Date('2024-01-15T10:30:45');
  
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(mockDate);
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  describe('formatDateForAPI', () => {
    it('should format date correctly for API', () => {
      const date = new Date('2024-01-15T10:30:45');
      expect(formatDateForAPI(date)).toBe('20240115103045');
    });

    it('should pad single digits with zeros', () => {
      const date = new Date('2024-01-05T08:05:09');
      expect(formatDateForAPI(date)).toBe('20240105080509');
    });

    it('should handle midnight correctly', () => {
      const date = new Date('2024-01-01T00:00:00');
      expect(formatDateForAPI(date)).toBe('20240101000000');
    });

    it('should handle end of year correctly', () => {
      const date = new Date('2024-12-31T23:59:59');
      expect(formatDateForAPI(date)).toBe('20241231235959');
    });
  });

  describe('parseAPIDate', () => {
    it('should parse API date correctly', () => {
      const apiDate = '20240115103045';
      const parsed = parseAPIDate(apiDate);
      
      expect(parsed.getFullYear()).toBe(2024);
      expect(parsed.getMonth()).toBe(0); // January is month 0
      expect(parsed.getDate()).toBe(15);
      expect(parsed.getHours()).toBe(10);
      expect(parsed.getMinutes()).toBe(30);
      expect(parsed.getSeconds()).toBe(45);
    });

    it('should handle midnight correctly', () => {
      const apiDate = '20240101000000';
      const parsed = parseAPIDate(apiDate);
      
      expect(parsed.getFullYear()).toBe(2024);
      expect(parsed.getMonth()).toBe(0);
      expect(parsed.getDate()).toBe(1);
      expect(parsed.getHours()).toBe(0);
      expect(parsed.getMinutes()).toBe(0);
      expect(parsed.getSeconds()).toBe(0);
    });

    it('should throw error for invalid format', () => {
      expect(() => parseAPIDate('invalid')).toThrow('Invalid API date format');
      expect(() => parseAPIDate('20240115')).toThrow('Invalid API date format');
      expect(() => parseAPIDate('202401151030456')).toThrow('Invalid API date format');
    });

    it('should be reversible with formatDateForAPI', () => {
      const originalDate = new Date('2024-06-15T14:25:33');
      const apiDate = formatDateForAPI(originalDate);
      const parsedDate = parseAPIDate(apiDate);
      
      expect(parsedDate.getTime()).toBe(originalDate.getTime());
    });
  });

  describe('formatDisplayDate', () => {
    it('should format date for display', () => {
      const date = new Date('2024-01-15T10:30:45');
      const formatted = formatDisplayDate(date);
      
      // The exact format depends on locale, but it should contain the date and time
      expect(formatted).toMatch(/2024/);
      expect(formatted).toMatch(/15/);
      expect(formatted).toMatch(/10/);
      expect(formatted).toMatch(/30/);
    });
  });

  describe('getStartOfMonth', () => {
    it('should return start of current month', () => {
      const startOfMonth = getStartOfMonth();
      
      expect(startOfMonth.getFullYear()).toBe(2024);
      expect(startOfMonth.getMonth()).toBe(0); // January
      expect(startOfMonth.getDate()).toBe(1);
      expect(startOfMonth.getHours()).toBe(0);
      expect(startOfMonth.getMinutes()).toBe(0);
      expect(startOfMonth.getSeconds()).toBe(0);
      expect(startOfMonth.getMilliseconds()).toBe(0);
    });

    it('should work correctly for different months', () => {
      vi.setSystemTime(new Date('2024-12-25T15:30:45'));
      const startOfMonth = getStartOfMonth();
      
      expect(startOfMonth.getFullYear()).toBe(2024);
      expect(startOfMonth.getMonth()).toBe(11); // December
      expect(startOfMonth.getDate()).toBe(1);
    });
  });

  describe('getEndOfDay', () => {
    it('should return end of current day when no date provided', () => {
      const endOfDay = getEndOfDay();
      
      expect(endOfDay.getFullYear()).toBe(2024);
      expect(endOfDay.getMonth()).toBe(0); // January
      expect(endOfDay.getDate()).toBe(15);
      expect(endOfDay.getHours()).toBe(23);
      expect(endOfDay.getMinutes()).toBe(59);
      expect(endOfDay.getSeconds()).toBe(59);
    });

    it('should return end of specified date', () => {
      const specificDate = new Date('2024-06-10T08:15:30');
      const endOfDay = getEndOfDay(specificDate);
      
      expect(endOfDay.getFullYear()).toBe(2024);
      expect(endOfDay.getMonth()).toBe(5); // June
      expect(endOfDay.getDate()).toBe(10);
      expect(endOfDay.getHours()).toBe(23);
      expect(endOfDay.getMinutes()).toBe(59);
      expect(endOfDay.getSeconds()).toBe(59);
    });

    it('should handle leap year correctly', () => {
      const leapYearDate = new Date('2024-02-29T12:00:00');
      const endOfDay = getEndOfDay(leapYearDate);
      
      expect(endOfDay.getDate()).toBe(29);
      expect(endOfDay.getMonth()).toBe(1); // February
    });
  });
});
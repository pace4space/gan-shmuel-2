import { describe, it, expect } from 'vitest';
import {
  convertAgorotToShekels,
  formatShekels,
  formatAgorot,
  formatCurrency,
} from '../currency';

describe('Currency Utils', () => {
  describe('convertAgorotToShekels', () => {
    it('should convert agorot to shekels correctly', () => {
      expect(convertAgorotToShekels(100)).toBe(1);
      expect(convertAgorotToShekels(150)).toBe(1.5);
      expect(convertAgorotToShekels(1)).toBe(0.01);
      expect(convertAgorotToShekels(0)).toBe(0);
    });

    it('should handle negative values', () => {
      expect(convertAgorotToShekels(-100)).toBe(-1);
    });

    it('should handle decimal precision correctly', () => {
      expect(convertAgorotToShekels(333)).toBe(3.33);
      expect(convertAgorotToShekels(123)).toBe(1.23);
    });
  });

  describe('formatShekels', () => {
    it('should format shekels with currency symbol and decimals', () => {
      expect(formatShekels(1)).toBe('₪1.00');
      expect(formatShekels(1.5)).toBe('₪1.50');
      expect(formatShekels(1000)).toBe('₪1,000.00');
      expect(formatShekels(0)).toBe('₪0.00');
    });

    it('should handle negative values', () => {
      expect(formatShekels(-1.5)).toBe('₪-1.50');
    });

    it('should format large numbers with commas', () => {
      expect(formatShekels(1234567.89)).toBe('₪1,234,567.89');
    });
  });

  describe('formatAgorot', () => {
    it('should format agorot with suffix', () => {
      expect(formatAgorot(100)).toBe('100 agorot');
      expect(formatAgorot(1500)).toBe('1,500 agorot');
      expect(formatAgorot(0)).toBe('0 agorot');
    });

    it('should handle negative values', () => {
      expect(formatAgorot(-100)).toBe('-100 agorot');
    });

    it('should format large numbers with commas', () => {
      expect(formatAgorot(1234567)).toBe('1,234,567 agorot');
    });
  });

  describe('formatCurrency', () => {
    it('should format shekels for amounts >= 1 shekel by default', () => {
      expect(formatCurrency(100)).toBe('₪1.00');
      expect(formatCurrency(150)).toBe('₪1.50');
      expect(formatCurrency(1000)).toBe('₪10.00');
    });

    it('should format agorot for amounts < 1 shekel by default', () => {
      expect(formatCurrency(50)).toBe('50 agorot');
      expect(formatCurrency(99)).toBe('99 agorot');
      expect(formatCurrency(0)).toBe('0 agorot');
    });

    it('should show both when showBoth is true', () => {
      expect(formatCurrency(150, true)).toBe('₪1.50 (150 agorot)');
      expect(formatCurrency(50, true)).toBe('₪0.50 (50 agorot)');
      expect(formatCurrency(1000, true)).toBe('₪10.00 (1,000 agorot)');
    });

    it('should handle edge cases', () => {
      expect(formatCurrency(100)).toBe('₪1.00'); // exactly 1 shekel
      expect(formatCurrency(-100)).toBe('₪-1.00'); // negative shekel
      expect(formatCurrency(-50)).toBe('-50 agorot'); // negative agorot
    });
  });
});
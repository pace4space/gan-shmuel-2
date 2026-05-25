/**
 * Currency conversion utilities for Israeli currency
 * 1 Shekel = 100 Agorot
 */

export const convertAgorotToShekels = (agorot: number): number => {
  return agorot / 100;
};

export const formatShekels = (shekels: number): string => {
  return `₪${shekels.toLocaleString('en-US', { 
    minimumFractionDigits: 2, 
    maximumFractionDigits: 2 
  })}`;
};

export const formatAgorot = (agorot: number): string => {
  return `${agorot.toLocaleString()} agorot`;
};

export const formatCurrency = (agorot: number, showBoth: boolean = false): string => {
  const shekels = convertAgorotToShekels(agorot);
  
  if (showBoth) {
    return `${formatShekels(shekels)} (${formatAgorot(agorot)})`;
  }
  
  // Show shekels for amounts >= 1 shekel, agorot for smaller amounts
  return shekels >= 1 ? formatShekels(shekels) : formatAgorot(agorot);
};
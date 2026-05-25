import { WeightUnit } from '@/types';

export const convertWeight = (weight: number, from: WeightUnit, to: WeightUnit): number => {
  if (from === to) return weight;
  
  if (from === 'kg' && to === 'lbs') {
    return weight * 2.20462;
  }
  
  if (from === 'lbs' && to === 'kg') {
    return weight / 2.20462;
  }
  
  return weight;
};

export const formatWeight = (weight: number, unit: WeightUnit): string => {
  return `${weight.toLocaleString()} ${unit}`;
};

export const parseContainers = (containersString: string): string[] => {
  return containersString
    .split(',')
    .map(container => container.trim())
    .filter(container => container.length > 0);
};

export const joinContainers = (containers: string[]): string => {
  return containers.join(', ');
};

export const calculateNetWeight = (bruto: number, truckTara: number, containerTaras: number[]): number => {
  const totalTara = truckTara + containerTaras.reduce((sum, tara) => sum + tara, 0);
  return Math.max(0, bruto - totalTara);
};
import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

/** Menggabungkan nama kelas Tailwind dan membuang kelas yang bertabrakan. */
export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs))
}

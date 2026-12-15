import { content } from '@/content/id'

function pad(value: number): string {
  return String(value).padStart(2, '0')
}

/** Mengubah waktu ISO menjadi tulisan seperti "2 Des 2026, 14.32" (zona waktu lokal). */
export function formatAuditTime(iso: string): string {
  const date = new Date(iso)
  const month = content.history.months[date.getMonth()] ?? ''
  const time = `${pad(date.getHours())}.${pad(date.getMinutes())}`
  return `${date.getDate()} ${month} ${date.getFullYear()}, ${time}`
}

/** Mengubah teks menjadi bentuk aman untuk nama berkas, mis. "Price Manipulation" -> "price-manipulation". */
export function slugify(text: string): string {
  return text
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
}

/** Parameter alamat (`?kunci=nilai`) seperti yang diterima halaman Next.js. */
export type SearchParams = Record<string, string | string[] | undefined>

/** Nilai pertama bila parameter diulang. */
export function firstParam(value: string | string[] | undefined): string | undefined {
  return Array.isArray(value) ? value[0] : value
}

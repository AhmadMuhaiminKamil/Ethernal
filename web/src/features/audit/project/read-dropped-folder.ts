import type { ProjectFile } from '../types'
import { IGNORED_DIRECTORIES } from './inspect-project'

function readFile(entry: FileSystemFileEntry): Promise<File> {
  return new Promise((resolve, reject) => entry.file(resolve, reject))
}

function readEntryBatch(reader: FileSystemDirectoryReader): Promise<FileSystemEntry[]> {
  return new Promise((resolve, reject) => reader.readEntries(resolve, reject))
}

/** `readEntries` mengembalikan isi folder per kelompok; ulangi sampai kelompok kosong. */
async function readAllEntries(reader: FileSystemDirectoryReader): Promise<FileSystemEntry[]> {
  const entries: FileSystemEntry[] = []
  for (
    let batch = await readEntryBatch(reader);
    batch.length > 0;
    batch = await readEntryBatch(reader)
  ) {
    entries.push(...batch)
  }
  return entries
}

async function collectFiles(entry: FileSystemEntry, parentPath: string): Promise<ProjectFile[]> {
  const path = parentPath ? `${parentPath}/${entry.name}` : entry.name

  if (entry.isFile) {
    return [{ path, file: await readFile(entry as FileSystemFileEntry) }]
  }
  if (IGNORED_DIRECTORIES.includes(entry.name)) return []

  const children = await readAllEntries((entry as FileSystemDirectoryEntry).createReader())
  const nested = await Promise.all(children.map((child) => collectFiles(child, path)))
  return nested.flat()
}

/** Membaca folder yang dilepas pada area unggah, termasuk seluruh subfolder. */
export async function readDroppedFolder(dataTransfer: DataTransfer): Promise<ProjectFile[]> {
  // Entri harus diambil sekarang juga: `dataTransfer.items` kosong setelah event selesai.
  const entries = Array.from(dataTransfer.items)
    .map((item) => item.webkitGetAsEntry())
    .filter((entry): entry is FileSystemEntry => entry !== null)

  const nested = await Promise.all(entries.map((entry) => collectFiles(entry, '')))
  return nested.flat()
}

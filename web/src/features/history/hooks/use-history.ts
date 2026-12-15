'use client'

import { useCallback, useEffect, useState } from 'react'
import { saveFile } from '@/lib/save-file'
import type { HistoryService } from '../services/history-service'
import type { HistoryListing } from '../types'

type LoadState =
  { status: 'loading' } | { status: 'error' } | { status: 'ready'; listing: HistoryListing }

/** Penanda untuk tindakan yang berlaku pada seluruh riwayat (Unduh semua). */
export const ALL_ENTRIES = 'all'

/** Memuat daftar riwayat dan menjalankan tindakan unduh dan hapus. */
export function useHistory(service: HistoryService) {
  const [loadState, setLoadState] = useState<LoadState>({ status: 'loading' })
  const [reloadToken, setReloadToken] = useState(0)
  const [busyId, setBusyId] = useState<string | null>(null)
  const [hasActionError, setHasActionError] = useState(false)

  useEffect(() => {
    let isCancelled = false
    service
      .list()
      .then((listing) => {
        if (!isCancelled) setLoadState({ status: 'ready', listing })
      })
      .catch(() => {
        if (!isCancelled) setLoadState({ status: 'error' })
      })
    return () => {
      isCancelled = true
    }
  }, [service, reloadToken])

  /** Memuat ulang daftar tanpa mengosongkan tampilan. */
  const refresh = useCallback(() => setReloadToken((token) => token + 1), [])

  /** Memuat ulang setelah galat: tampilan kembali ke keadaan memuat. */
  const reload = useCallback(() => {
    setLoadState({ status: 'loading' })
    refresh()
  }, [refresh])

  const runAction = useCallback(async (id: string, action: () => Promise<void>) => {
    setBusyId(id)
    setHasActionError(false)
    try {
      await action()
    } catch {
      setHasActionError(true)
    } finally {
      setBusyId(null)
    }
  }, [])

  const downloadEntry = useCallback(
    (id: string) => runAction(id, async () => saveFile(await service.downloadEntry(id))),
    [runAction, service],
  )

  const downloadAll = useCallback(
    () => runAction(ALL_ENTRIES, async () => saveFile(await service.downloadAll())),
    [runAction, service],
  )

  const remove = useCallback(
    (id: string) =>
      runAction(id, async () => {
        await service.remove(id)
        refresh()
      }),
    [refresh, runAction, service],
  )

  return { loadState, busyId, hasActionError, reload, downloadEntry, downloadAll, remove }
}

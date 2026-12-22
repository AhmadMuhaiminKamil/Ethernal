/**
 * Semua teks antarmuka (Bahasa Indonesia) berada di sini agar mudah ditinjau dan diubah.
 * Istilah dan urutan mengikuti subbab 3.3 pada laporan.
 */
export const content = {
  meta: {
    title: 'Ethernal | Audit smart contract token ERC-20',
    description:
      'Ethernal memeriksa smart contract token ERC-20, membuktikan setiap temuan dengan PoC pada simulasi EVM lokal, lalu memperbaiki dan menguji ulang kodenya.',
  },

  header: {
    repository: 'Repositori',
    switchTheme: { light: 'Ganti ke tema terang', dark: 'Ganti ke tema gelap' },
    navLabel: 'Navigasi utama',
    nav: {
      audit: 'Audit',
      history: 'Riwayat',
    },
  },

  history: {
    metaTitle: 'Riwayat audit | Ethernal',
    eyebrow: 'Audit smart contract token ERC-20',
    title: 'Riwayat audit',
    description:
      'Setiap audit yang selesai disimpan otomatis di folder riwayat pada komputer ini. Unduh laporan dan kode yang sudah diperbaiki, atau hapus audit yang tidak diperlukan lagi.',
    count: (total: number) => `${total} audit tersimpan`,
    downloadAll: 'Unduh semua',
    columns: {
      project: 'Proyek',
      time: 'Waktu audit',
      found: 'Ditemukan',
      fixed: 'Diperbaiki',
      actions: 'Aksi',
    },
    download: 'Unduh',
    remove: 'Hapus',
    downloadLabel: (project: string) => `Unduh audit ${project}`,
    removeLabel: (project: string) => `Hapus audit ${project}`,
    removeConfirm: (project: string) =>
      `Hapus audit "${project}" dari riwayat? Tindakan ini tidak dapat dibatalkan.`,
    storage: {
      label: 'Direktori penyimpanan riwayat',
      note: 'di dalam folder hasil git clone Ethernal pada komputer ini. Riwayat tidak dikirim ke server.',
    },
    archiveNote:
      'Unduh menyimpan laporan Markdown dan kode yang sudah diperbaiki dalam satu berkas ZIP, sedangkan Unduh semua menggabungkan seluruh audit ke satu berkas ZIP.',
    loading: 'Memuat riwayat…',
    loadFailed: 'Riwayat tidak dapat dimuat.',
    retry: 'Coba lagi',
    actionFailed: 'Tindakan gagal. Coba lagi.',
    empty: {
      title: 'Belum ada audit tersimpan',
      description: 'Audit yang selesai akan tersimpan otomatis di sini.',
      startAudit: 'Mulai audit',
    },
    months: ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'],
  },

  hero: {
    eyebrow: 'Audit smart contract token ERC-20',
    description:
      'Ethernal memeriksa smart contract token ERC-20, membuktikan setiap temuan dengan PoC pada simulasi EVM lokal, lalu memperbaiki dan menguji ulang kodenya.',
    steps: [
      'Unggah folder proyek smart contract',
      'Mulai audit dan pantau kelima tahapnya',
      'Baca laporan, lalu unduh berkas dan kode yang sudah diperbaiki',
    ],
  },

  upload: {
    title: 'Unggah proyek',
    collapsedTitle: 'Unggah proyek',
    dropzoneTitle: 'Tarik dan lepas folder proyek di sini',
    dropzoneHint: 'Folder berisi kode Solidity. Library yang dibutuhkan dipasang otomatis.',
    chooseFolder: 'Pilih folder',
    summaryTitle: 'Ringkasan masukan',
    uploadedBadge: 'Terunggah',
    labels: {
      project: 'Proyek yang diunggah',
      categories: 'Jumlah kategori yang diperiksa',
      verification: 'Jenis verifikasi',
      solidityFiles: 'Jumlah berkas .sol',
    },
    verificationValue: 'Dinamis dengan PoC (Foundry, simulasi EVM lokal)',
    startAudit: 'Mulai audit',
    categoriesSuffix: 'kategori',
    solidityFilesSuffix: 'berkas .sol',
    errors: {
      noSolidity: 'Folder tidak berisi berkas Solidity (.sol). Pilih folder proyek yang benar.',
      unreadable: 'Folder tidak dapat dibaca. Coba pilih folder lagi.',
    },
  },

  progress: {
    title: 'Proses audit',
    overall: 'Kemajuan keseluruhan',
    stageLabel: (id: number) => `Tahap ${id}`,
    categoryProgress: (current: number, total: number) => `Kategori ${current} dari ${total}`,
    collapsedSummary: (done: number, total: number) => `${done} dari ${total} tahap selesai`,
    status: {
      waiting: 'Menunggu',
      running: 'Berjalan',
      done: 'Selesai',
      failed: 'Gagal',
    },
    announcement: (stageName: string, status: string) => `${stageName}: ${status}`,
    // Berbahasa Inggris agar seragam dengan penalaran asli LLM yang ditampilkan di dalamnya.
    activity: {
      label: (stage: string) => `LLM activity, ${stage}`,
      running: 'Running',
      kinds: {
        think: 'Think',
        act: 'Act',
        observe: 'Observe',
        system: 'System',
      },
      waiting: 'Waiting for the LLM',
      writing: 'The LLM is writing',
      showDetail: 'Show details',
      hideDetail: 'Hide details',
    },
    compileError: {
      title: 'Proyek gagal dikompilasi',
      description:
        'Pemeriksaan dihentikan dan laporan tidak disusun. Perbaiki kesalahan berikut, lalu unggah ulang proyek.',
      messageLabel: 'Pesan kesalahan kompilasi',
      retry: 'Unggah ulang',
    },
  },

  report: {
    title: 'Laporan',
    sampleBadge: 'Data contoh, bukan hasil audit sungguhan',
    subtitle: 'Hanya memuat temuan yang terbukti dengan PoC.',
    found: 'Kerentanan ditemukan',
    fixed: 'Sudah diperbaiki',
    fixedOutOf: (total: number) => `dari ${total} temuan`,
    notCountedNote:
      'Temuan yang perbaikannya belum berhasil tidak dihitung sebagai sudah diperbaiki.',
    findingNumber: (number: number) => `#${number}`,
    fixStatus: {
      fixed: 'Diperbaiki',
      'fix-failed': 'Perbaikan belum berhasil',
    },
    copyLocation: 'Salin lokasi',
    locationCopied: 'Lokasi disalin',
    downloadReport: 'Unduh laporan',
    downloadFixedCode: 'Unduh kode yang sudah diperbaiki',
    preparingDownload: 'Menyiapkan…',
    downloadFailed: 'Berkas gagal diunduh. Coba lagi.',
    originalCodeNote: 'Perbaikan ditulis pada salinan proyek. Kode asli tidak diubah.',
    savedToHistoryPrefix: 'Audit ini tersimpan otomatis di ',
    savedToHistoryLink: 'Riwayat',
    savedToHistorySuffix: '.',
    empty: {
      title: 'Tidak ada kerentanan yang terbukti pada sepuluh kategori yang diperiksa.',
      description:
        'Hasil ini hanya berlaku untuk sepuluh kategori tersebut, bukan untuk seluruh jenis kerentanan.',
    },
    restart: 'Audit proyek lain',
  },

  footer: {
    reportIssuesPrefix: 'Kerusakan atau gangguan dapat dilaporkan melalui ',
    reportIssuesLink: 'repositori GitHub',
    reportIssuesSuffix: '.',
    builtWith: (modelLabel: string) => `Dibangun dengan ${modelLabel} dan Foundry`,
  },

  reportFile: {
    title: (projectName: string) => `Laporan audit Ethernal: ${projectName}`,
    summaryHeading: 'Ringkasan',
    foundLine: (count: number) => `Kerentanan ditemukan: ${count}`,
    fixedLine: (count: number) => `Sudah diperbaiki: ${count}`,
    findingsHeading: 'Temuan',
    categoryLabel: 'Kategori',
    locationLabel: 'Lokasi',
    statusLabel: 'Status perbaikan',
    reasonLabel: 'Alasan',
    pocHeading: 'Kode PoC',
    patchHeading: 'Perubahan kode',
    noFindings: 'Tidak ada kerentanan yang terbukti pada sepuluh kategori yang diperiksa.',
    sampleNotice: 'Berkas ini dibuat dari data contoh, bukan hasil audit sungguhan.',
  },
} as const

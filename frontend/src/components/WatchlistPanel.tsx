import { useState, type KeyboardEvent } from 'react';
import { Pencil, Trash2 } from 'lucide-react';
import type { WatchlistItem } from '../types/watchlist';

type WatchlistPanelProps = {
  items: WatchlistItem[];
  countryByCity: Record<string, string>;
  isLoading: boolean;
  onUpdateLabel: (itemId: number, label: string | null) => Promise<void>;
  onDeleteItem: (itemId: number, cityName: string) => Promise<void>;
};

export function WatchlistPanel({
  items,
  countryByCity,
  isLoading,
  onUpdateLabel,
  onDeleteItem,
}: WatchlistPanelProps) {
  const [editingId, setEditingId] = useState<number | null>(null);
  const [labelDraft, setLabelDraft] = useState('');
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [busyId, setBusyId] = useState<number | null>(null);

  if (isLoading) {
    return (
      <div aria-busy="true" className="border-border mt-md border-t">
        {[0, 1].map((row) => (
          <div
            key={row}
            className="gap-md border-border py-sm flex items-center justify-between border-b"
          >
            <div className="space-y-2">
              <div className="bg-muted h-4 w-32 animate-pulse rounded motion-reduce:animate-none" />
              <div className="bg-muted h-3 w-20 animate-pulse rounded motion-reduce:animate-none" />
            </div>
            <div className="gap-xs flex">
              <div className="bg-muted h-8 w-16 animate-pulse rounded-lg motion-reduce:animate-none" />
              <div className="bg-muted h-8 w-16 animate-pulse rounded-lg motion-reduce:animate-none" />
            </div>
          </div>
        ))}
      </div>
    );
  }

  if (items.length === 0) {
    return (
      <p className="text-muted-foreground mt-md border-border border-t pt-md text-sm">
        Belum ada kota pantau. Tambahkan kota untuk mulai membandingkan.
      </p>
    );
  }

  function startEdit(item: WatchlistItem) {
    setDeletingId(null);
    setEditingId(item.id);
    setLabelDraft(item.label ?? '');
  }

  function cancelEdit() {
    setEditingId(null);
    setLabelDraft('');
  }

  async function saveEdit(itemId: number) {
    if (busyId !== null) return;
    setBusyId(itemId);
    try {
      const cleaned = labelDraft.trim();
      await onUpdateLabel(itemId, cleaned.length > 0 ? cleaned : null);
      setEditingId(null);
      setLabelDraft('');
    } finally {
      setBusyId(null);
    }
  }

  function handleEditKeyDown(
    event: KeyboardEvent<HTMLInputElement>,
    itemId: number,
  ) {
    if (event.key === 'Enter') {
      event.preventDefault();
      void saveEdit(itemId);
    } else if (event.key === 'Escape') {
      event.preventDefault();
      cancelEdit();
    }
  }

  function startDelete(itemId: number) {
    setEditingId(null);
    setDeletingId(itemId);
  }

  function cancelDelete() {
    setDeletingId(null);
  }

  async function confirmDelete(item: WatchlistItem) {
    if (busyId !== null) return;
    setBusyId(item.id);
    try {
      await onDeleteItem(item.id, item.city);
      setDeletingId(null);
    } finally {
      setBusyId(null);
    }
  }

  return (
    <ul className="mt-md border-border border-t">
      {items.map((item) => {
        const isEditing = editingId === item.id;
        const isDeleting = deletingId === item.id;
        const isRowBusy = busyId === item.id;
        const country = countryByCity[item.city.toLowerCase()];
        const cityHeadingId = `watchlist-city-${item.id}`;

        return (
          <li
            key={item.id}
            className="gap-md border-border py-sm flex flex-col border-b sm:flex-row sm:items-center sm:justify-between"
          >
            {isEditing ? (
              <div className="gap-sm flex w-full flex-col">
                <div>
                  <span className="text-foreground font-medium">
                    {item.city}
                  </span>
                  {country && (
                    <span className="text-muted-foreground text-sm">
                      {' '}
                      · {country}
                    </span>
                  )}
                </div>
                <div className="gap-xs flex flex-wrap items-center">
                  <label htmlFor={`label-input-${item.id}`} className="sr-only">
                    Label untuk {item.city}
                  </label>
                  <input
                    id={`label-input-${item.id}`}
                    type="text"
                    value={labelDraft}
                    onChange={(event) => setLabelDraft(event.target.value)}
                    onKeyDown={(event) => handleEditKeyDown(event, item.id)}
                    placeholder="Label pilihan, mis. Kota asal"
                    disabled={isRowBusy}
                    autoFocus
                    className="border-border bg-background text-foreground placeholder:text-muted-foreground focus-visible:ring-ring/40 min-w-[12rem] flex-1 rounded-lg border px-3 py-1.5 text-sm focus-visible:ring-3 focus-visible:outline-none"
                  />
                  <button
                    type="button"
                    onClick={() => void saveEdit(item.id)}
                    disabled={isRowBusy}
                    className="bg-primary text-primary-foreground hover:bg-primary/90 focus-visible:ring-ring/40 cursor-pointer rounded-lg px-3 py-1.5 text-sm font-medium transition-colors duration-200 focus-visible:ring-3 focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    {isRowBusy ? 'Menyimpan...' : 'Simpan'}
                  </button>
                  <button
                    type="button"
                    onClick={cancelEdit}
                    disabled={isRowBusy}
                    className="border-border text-foreground hover:bg-muted focus-visible:ring-ring/40 cursor-pointer rounded-lg border px-3 py-1.5 text-sm transition-colors duration-200 focus-visible:ring-3 focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    Batal
                  </button>
                </div>
              </div>
            ) : (
              <>
                <div className="min-w-0">
                  <div id={cityHeadingId} className="truncate">
                    <span className="text-foreground font-medium">
                      {item.city}
                    </span>
                    {country && (
                      <span className="text-muted-foreground text-sm">
                        {' '}
                        · {country}
                      </span>
                    )}
                  </div>
                  {item.label && (
                    <p className="text-muted-foreground text-xs">
                      &ldquo;{item.label}&rdquo;
                    </p>
                  )}
                </div>

                {isDeleting ? (
                  <div className="gap-xs flex flex-wrap items-center">
                    <span className="text-foreground text-sm">
                      Hapus kota ini?
                    </span>
                    <button
                      type="button"
                      onClick={() => void confirmDelete(item)}
                      disabled={isRowBusy}
                      aria-describedby={cityHeadingId}
                      className="text-destructive hover:bg-destructive/10 focus-visible:ring-ring/40 cursor-pointer rounded-lg px-2.5 py-1 text-sm font-medium transition-colors duration-200 focus-visible:ring-3 focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-50"
                    >
                      {isRowBusy ? 'Menghapus...' : 'Ya, hapus'}
                    </button>
                    <button
                      type="button"
                      onClick={cancelDelete}
                      disabled={isRowBusy}
                      className="border-border text-foreground hover:bg-muted focus-visible:ring-ring/40 cursor-pointer rounded-lg border px-2.5 py-1 text-sm transition-colors duration-200 focus-visible:ring-3 focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-50"
                    >
                      Batal
                    </button>
                  </div>
                ) : (
                  <div className="gap-xs flex shrink-0 items-center">
                    <button
                      type="button"
                      onClick={() => startEdit(item)}
                      className="border-border text-foreground hover:bg-muted focus-visible:ring-ring/40 inline-flex cursor-pointer items-center gap-1.5 rounded-lg border px-2.5 py-1 text-sm transition-colors duration-200 focus-visible:ring-3 focus-visible:outline-none"
                    >
                      <Pencil size={16} aria-hidden="true" />
                      <span>Ubah</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => startDelete(item.id)}
                      className="text-destructive hover:bg-destructive/10 focus-visible:ring-ring/40 inline-flex cursor-pointer items-center gap-1.5 rounded-lg px-2.5 py-1 text-sm transition-colors duration-200 focus-visible:ring-3 focus-visible:outline-none"
                    >
                      <Trash2 size={16} aria-hidden="true" />
                      <span>Hapus</span>
                    </button>
                  </div>
                )}
              </>
            )}
          </li>
        );
      })}
    </ul>
  );
}
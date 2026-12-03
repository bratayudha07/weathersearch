import { useCallback, useEffect, useMemo, useState, type FormEvent } from 'react';
import { Plus } from 'lucide-react';
import {
  ApiError,
  createWatchlistItem,
  deleteWatchlistItem,
  fetchComparison,
  fetchWatchlist,
  updateWatchlistItem,
} from '../lib/api';
import type { ComparisonRow, WatchlistItem } from '../types/watchlist';
import { ComparisonTable } from './ComparisonTable';
import { WatchlistPanel } from './WatchlistPanel';

const MAX_WATCHLIST_ITEMS = 5;

export function ComparisonApp() {
  const [watchlist, setWatchlist] = useState<WatchlistItem[]>([]);
  const [comparisonRows, setComparisonRows] = useState<ComparisonRow[]>([]);
  const [cityInput, setCityInput] = useState('');
  const [isInitialLoading, setIsInitialLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    try {
      const [items, comparison] = await Promise.all([
        fetchWatchlist(),
        fetchComparison(),
      ]);
      setWatchlist(items);
      setComparisonRows(comparison.items);
      setErrorMessage(null);
    } catch (error) {
      if (error instanceof ApiError) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage('Gagal memuat daftar pantau dari server.');
      }
    } finally {
      setIsInitialLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  const isLimitReached = watchlist.length >= MAX_WATCHLIST_ITEMS;

  const countryByCity = useMemo(() => {
    const map: Record<string, string> = {};
    for (const row of comparisonRows) {
      if (row.report?.location.country) {
        map[row.city.toLowerCase()] = row.report.location.country;
      }
    }
    return map;
  }, [comparisonRows]);

  async function handleAddCity(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmedCity = cityInput.trim();
    if (!trimmedCity || isSubmitting || isLimitReached) return;

    setIsSubmitting(true);
    setErrorMessage(null);
    setStatusMessage(null);

    try {
      const created = await createWatchlistItem({
        city: trimmedCity,
        label: null,
      });
      setCityInput('');
      await loadAll();
      setStatusMessage(`${created.city} ditambahkan.`);
    } catch (error) {
      if (error instanceof ApiError) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage('Gagal menambahkan kota ke daftar pantau.');
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleUpdateLabel(itemId: number, label: string | null) {
    setErrorMessage(null);
    setStatusMessage(null);
    try {
      const updated = await updateWatchlistItem(itemId, { label });
      await loadAll();
      setStatusMessage(`Label ${updated.city} diperbarui.`);
    } catch (error) {
      if (error instanceof ApiError) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage('Gagal memperbarui label kota.');
      }
      throw error;
    }
  }

  async function handleDeleteItem(itemId: number, cityName: string) {
    setErrorMessage(null);
    setStatusMessage(null);
    try {
      await deleteWatchlistItem(itemId);
      await loadAll();
      setStatusMessage(`${cityName} dihapus.`);
    } catch (error) {
      if (error instanceof ApiError) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage('Gagal menghapus kota dari daftar pantau.');
      }
      throw error;
    }
  }

  return (
    <div className="gap-xl flex flex-col">
      <section
        aria-labelledby="watchlist-heading"
        className="border-border bg-card/70 p-lg rounded-xl border shadow-md backdrop-blur-md"
      >
        <div className="gap-xs flex flex-col">
          <h2
            id="watchlist-heading"
            className="text-foreground text-lg font-semibold"
          >
            Kota pantau
          </h2>
          <p className="text-muted-foreground max-w-prose text-sm">
            Pantau sampai lima kota, lalu bandingkan dalam satu tabel.
          </p>
        </div>

        <form
          onSubmit={(event) => void handleAddCity(event)}
          className="mt-md gap-sm flex flex-col sm:flex-row sm:items-center"
        >
          <label htmlFor="watchlist-city-input" className="sr-only">
            Tambah kota pantau
          </label>
          <input
            id="watchlist-city-input"
            type="text"
            value={cityInput}
            onChange={(event) => setCityInput(event.target.value)}
            placeholder="Contoh: Bandung"
            disabled={isLimitReached || isSubmitting}
            className="border-border bg-background text-foreground placeholder:text-muted-foreground focus-visible:ring-ring/40 w-full flex-1 rounded-xl border px-3.5 py-2 text-sm focus-visible:ring-3 focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={isLimitReached || isSubmitting || !cityInput.trim()}
            className="bg-primary text-primary-foreground hover:bg-primary/90 focus-visible:ring-ring/40 inline-flex cursor-pointer items-center justify-center gap-1.5 rounded-xl px-4 py-2 text-sm font-medium transition-colors duration-200 focus-visible:ring-3 focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Plus size={16} aria-hidden="true" />
            <span>{isSubmitting ? 'Menambah...' : 'Tambah'}</span>
          </button>
        </form>

        {isLimitReached && (
          <p className="text-muted-foreground mt-xs text-xs">
            Maksimal 5 kota
          </p>
        )}

        {statusMessage && (
          <p
            role="status"
            className="text-foreground bg-muted/70 mt-sm rounded-lg px-3 py-2 text-sm"
          >
            {statusMessage}
          </p>
        )}

        {errorMessage && (
          <div
            role="alert"
            className="border-destructive/30 bg-destructive/10 text-destructive mt-sm rounded-lg border px-3 py-2 text-sm"
          >
            {errorMessage}
          </div>
        )}

        <WatchlistPanel
          items={watchlist}
          countryByCity={countryByCity}
          isLoading={isInitialLoading}
          onUpdateLabel={handleUpdateLabel}
          onDeleteItem={handleDeleteItem}
        />
      </section>

      <section
        aria-labelledby="comparison-heading"
        className="gap-md flex flex-col"
      >
        <h2
          id="comparison-heading"
          className="text-foreground text-lg font-semibold"
        >
          Perbandingan cuaca
        </h2>
        <ComparisonTable rows={comparisonRows} isLoading={isInitialLoading} />
      </section>
    </div>
  );
}
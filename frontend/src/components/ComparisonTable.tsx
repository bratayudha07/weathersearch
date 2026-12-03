import { TriangleAlert } from 'lucide-react';
import { formatNumber } from '../lib/format';
import { iconForCode } from '../lib/weather-icon';
import type { ComparisonRow } from '../types/watchlist';

type ComparisonTableProps = {
  rows: ComparisonRow[];
  isLoading: boolean;
};

export function ComparisonTable({ rows, isLoading }: ComparisonTableProps) {
  if (isLoading) {
    return (
      <div
        role="region"
        aria-label="Tabel perbandingan"
        aria-busy="true"
        tabIndex={0}
        className="border-border bg-card/70 focus-visible:ring-ring/40 overflow-x-auto rounded-xl border shadow-md backdrop-blur-md focus-visible:ring-3 focus-visible:outline-none"
      >
        <table className="w-full min-w-[34rem] border-collapse text-sm">
          <caption className="sr-only">Perbandingan cuaca kota pantau</caption>
          <thead>
            <tr>
              <th
                scope="col"
                className="text-muted-foreground border-border px-md py-sm border-b text-left text-xs font-medium tracking-wide uppercase"
              >
                Kota
              </th>
              <th
                scope="col"
                className="text-muted-foreground border-border px-md py-sm border-b text-right text-xs font-medium tracking-wide uppercase"
              >
                Suhu
              </th>
              <th
                scope="col"
                className="text-muted-foreground border-border px-md py-sm border-b text-right text-xs font-medium tracking-wide uppercase"
              >
                Hujan
              </th>
              <th
                scope="col"
                className="text-muted-foreground border-border px-md py-sm border-b text-left text-xs font-medium tracking-wide uppercase"
              >
                Kondisi
              </th>
              <th
                scope="col"
                className="text-muted-foreground border-border px-md py-sm border-b text-left text-xs font-medium tracking-wide uppercase"
              >
                Status
              </th>
            </tr>
          </thead>
          <tbody>
            {[0, 1, 2].map((skeletonRow) => (
              <tr key={skeletonRow}>
                <td className="border-border px-md py-sm border-b align-middle">
                  <div className="bg-muted h-4 w-28 animate-pulse rounded motion-reduce:animate-none" />
                </td>
                <td className="border-border px-md py-sm border-b text-right align-middle">
                  <div className="bg-muted ml-auto h-4 w-14 animate-pulse rounded motion-reduce:animate-none" />
                </td>
                <td className="border-border px-md py-sm border-b text-right align-middle">
                  <div className="bg-muted ml-auto h-4 w-14 animate-pulse rounded motion-reduce:animate-none" />
                </td>
                <td className="border-border px-md py-sm border-b align-middle">
                  <div className="bg-muted h-4 w-24 animate-pulse rounded motion-reduce:animate-none" />
                </td>
                <td className="border-border px-md py-sm border-b align-middle">
                  <div className="bg-muted h-4 w-16 animate-pulse rounded motion-reduce:animate-none" />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  if (rows.length === 0) {
    return (
      <p className="text-muted-foreground text-sm">
        Belum ada kota pantau. Tambahkan kota untuk mulai membandingkan.
      </p>
    );
  }

  const allFailed = rows.every((row) => row.report === null);

  return (
    <div className="gap-sm flex flex-col">
      {allFailed && (
        <div
          role="alert"
          className="border-destructive/30 bg-destructive/10 text-destructive rounded-xl border px-4 py-3 text-sm"
        >
          Sebagian data gagal diambil.
        </div>
      )}

      <div
        role="region"
        aria-label="Tabel perbandingan"
        tabIndex={0}
        className="border-border bg-card/70 focus-visible:ring-ring/40 overflow-x-auto rounded-xl border shadow-md backdrop-blur-md focus-visible:ring-3 focus-visible:outline-none"
      >
        <table className="w-full min-w-[34rem] border-collapse text-sm">
          <caption className="sr-only">Perbandingan cuaca kota pantau</caption>
          <thead>
            <tr>
              <th
                scope="col"
                className="text-muted-foreground border-border px-md py-sm border-b text-left text-xs font-medium tracking-wide uppercase"
              >
                Kota
              </th>
              <th
                scope="col"
                className="text-muted-foreground border-border px-md py-sm border-b text-right text-xs font-medium tracking-wide uppercase"
              >
                Suhu
              </th>
              <th
                scope="col"
                className="text-muted-foreground border-border px-md py-sm border-b text-right text-xs font-medium tracking-wide uppercase"
              >
                Hujan
              </th>
              <th
                scope="col"
                className="text-muted-foreground border-border px-md py-sm border-b text-left text-xs font-medium tracking-wide uppercase"
              >
                Kondisi
              </th>
              <th
                scope="col"
                className="text-muted-foreground border-border px-md py-sm border-b text-left text-xs font-medium tracking-wide uppercase"
              >
                Status
              </th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => {
              const report = row.report;
              const isFailed = report === null;
              const displayTitle = row.label ?? row.city;
              const WeatherIcon = report
                ? iconForCode(report.current_weather.weather_code)
                : null;

              return (
                <tr
                  key={row.city}
                  className={
                    isFailed
                      ? 'bg-destructive/10 text-destructive transition-colors duration-150'
                      : 'hover:bg-muted/60 transition-colors duration-150'
                  }
                >
                  <th
                    scope="row"
                    className="border-border px-md py-sm border-b text-left align-middle font-medium"
                  >
                    <div className="text-foreground">{displayTitle}</div>
                    {report?.location.country && (
                      <div className="text-muted-foreground text-xs font-normal">
                        {row.label ? `${row.city} · ` : ''}
                        {report.location.country}
                      </div>
                    )}
                    {!report && row.label && (
                      <div className="text-muted-foreground text-xs font-normal">
                        {row.city}
                      </div>
                    )}
                  </th>

                  <td className="border-border px-md py-sm border-b text-right align-middle tabular-nums">
                    {report
                      ? `${formatNumber(report.current_weather.temperature)} °C`
                      : '—'}
                  </td>

                  <td className="border-border px-md py-sm border-b text-right align-middle tabular-nums">
                    {report
                      ? `${formatNumber(report.current_weather.precipitation)} mm`
                      : '—'}
                  </td>

                  <td className="border-border px-md py-sm border-b align-middle">
                    {report && WeatherIcon ? (
                      <span className="inline-flex items-center gap-2">
                        <WeatherIcon
                          size={16}
                          aria-hidden="true"
                          className="text-primary shrink-0"
                        />
                        <span>{report.current_weather.condition}</span>
                      </span>
                    ) : (
                      '—'
                    )}
                  </td>

                  <td className="border-border px-md py-sm border-b align-middle">
                    {isFailed ? (
                      <span className="text-destructive inline-flex items-center gap-1.5 font-medium">
                        <TriangleAlert size={16} aria-hidden="true" />
                        <span>Gagal diambil</span>
                      </span>
                    ) : null}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
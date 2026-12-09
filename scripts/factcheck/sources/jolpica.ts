/** Jolpica F1 (the successor of the Ergast API): Formula 1 champions and title counts. */
import type { SourceClient } from '../http';
import type { Lookup } from '../types';
import { key } from '../text';

export const JOLPICA = 'Jolpica F1';

interface Driver {
  driverId: string;
  givenName: string;
  familyName: string;
}
interface Constructor {
  constructorId: string;
  name: string;
}

export class Jolpica {
  constructor(
    private readonly http: SourceClient,
    private readonly baseUrl: string,
  ) {}

  /** Champion of a season. */
  async champion(year: number, kind: 'drivers' | 'constructors'): Promise<Lookup> {
    const url = `${this.baseUrl}/${year}/${kind === 'drivers' ? 'driverstandings' : 'constructorstandings'}/1.json`;
    const timeSensitive = year >= new Date().getUTCFullYear() - 1;
    const res = (await this.http.getJson<any>(url, { timeSensitive })) as any;
    const lists = res?.MRData?.StandingsTable?.StandingsLists ?? [];
    if (!lists.length) return { values: [], notFound: true, url, note: `no ${year} ${kind} standings` };
    const top = lists[0][kind === 'drivers' ? 'DriverStandings' : 'ConstructorStandings']?.[0];
    if (!top) return { values: [], notFound: true, url };
    if (kind === 'drivers') {
      const d: Driver = top.Driver;
      return { values: [{ label: `${d.givenName} ${d.familyName}`, aliases: [d.familyName] }], url, subject: `${year} drivers' championship` };
    }
    const c: Constructor = top.Constructor;
    return { values: [{ label: c.name }], url, subject: `${year} constructors' championship` };
  }

  /** How many drivers' titles a driver has won. */
  async titleCount(driverName: string): Promise<Lookup> {
    const url = `${this.baseUrl}/driverstandings/1.json?limit=100`;
    const res = (await this.http.getJson<any>(url, { timeSensitive: true })) as any;
    const lists: any[] = res?.MRData?.StandingsTable?.StandingsLists ?? [];
    if (!lists.length) return { values: [], notFound: true, url };
    const want = key(driverName);
    let n = 0;
    let matched = '';
    for (const l of lists) {
      const d: Driver | undefined = l.DriverStandings?.[0]?.Driver;
      if (!d) continue;
      const full = `${d.givenName} ${d.familyName}`;
      if (key(full) === want || key(d.familyName) === want) {
        n++;
        matched = full;
      }
    }
    if (!matched) return { values: [{ label: '0' }], url, subject: driverName, note: `${driverName} has no drivers' title` };
    return { values: [{ label: String(n) }], url, subject: matched };
  }
}

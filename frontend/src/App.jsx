import { useEffect, useRef, useState } from 'react'
import { getStats, searchEvents, uploadArchive } from './services/api'

const FILTERS = [
  { key: 'serialno', label: 'Serial no.', group: 'Event information', numeric: true, example: '75401' },
  { key: 'version', label: 'Version', group: 'Event information', numeric: true, example: '2' },
  { key: 'account-id', label: 'Account ID', group: 'Event information', numeric: true, example: '349688856' },
  { key: 'instance-id', label: 'Instance ID', group: 'Event information', example: 'eni-110090704' },
  { key: 'srcaddr', label: 'Source address', group: 'Network', example: '212.6.1.20' },
  { key: 'dstaddr', label: 'Destination address', group: 'Network', example: '177.24.8.125' },
  { key: 'srcport', label: 'Source port', group: 'Network', numeric: true, example: '518' },
  { key: 'dstport', label: 'Destination port', group: 'Network', numeric: true, example: '44860' },
  { key: 'protocol', label: 'Protocol', group: 'Network', numeric: true, example: '5' },
  { key: 'packets', label: 'Packets', group: 'Traffic information', numeric: true, example: '8' },
  { key: 'bytes', label: 'Bytes', group: 'Traffic information', numeric: true, example: '26708' },
  { key: 'starttime', label: 'Start time', group: 'Time', numeric: true, example: '1725800764' },
  { key: 'endtime', label: 'End time', group: 'Time', numeric: true, example: '1725806595' },
  { key: 'action', label: 'Action', group: 'Status', example: 'REJECT' },
  { key: 'log-status', label: 'Log status', group: 'Status', example: 'OK' },
]
const GROUPS = ['Network', 'Event information', 'Traffic information', 'Time', 'Status']

function Icon({ name, className = 'h-5 w-5' }) {
  const paths = {
    grid: <><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></>,
    upload: <><path d="M12 16V4m0 0L7 9m5-5l5 5"/><path d="M4 15v4h16v-4"/></>,
    search: <><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></>,
    database: <><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v6c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 11v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6"/></>,
  }
  return <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" className={className}>{paths[name]}</svg>
}

function App() {
  const [filters, setFilters] = useState({})
  const [results, setResults] = useState([])
  const [meta, setMeta] = useState({ total: 0, page: 1, page_size: 25, total_pages: 0, search_time_ms: 0 })
  const [stats, setStats] = useState({ event_count: 0, file_count: 0, import_status: 'not_imported' })
  const [loading, setLoading] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [selectedFile, setSelectedFile] = useState(null)
  const [message, setMessage] = useState(null)
  const [error, setError] = useState('')
  const [searched, setSearched] = useState(false)
  const [expanded, setExpanded] = useState(null)
  const inputRef = useRef(null)

  const refreshStats = () => getStats().then(setStats).catch(() => {})
  useEffect(() => { refreshStats() }, [])

  const activeCount = Object.values(filters).filter(value => String(value).trim()).length

  const runSearch = async (page = 1) => {
    setLoading(true)
    setError('')
    setSearched(true)
    try {
      const data = await searchEvents(filters, page, 25)
      setResults(data.results || [])
      setMeta(data)
    } catch (err) {
      setError(err.message)
      setResults([])
    } finally {
      setLoading(false)
    }
  }

  const clearFilters = () => {
    setFilters({})
    setResults([])
    setMeta({ total: 0, page: 1, page_size: 25, total_pages: 0, search_time_ms: 0 })
    setSearched(false)
    setError('')
  }

  const handleUpload = async (file) => {
    if (!file) return
    setSelectedFile(file)
    setMessage(null)
    setError('')
    if (!file.name.toLowerCase().endsWith('.tgz')) {
      setMessage({ type: 'error', text: 'Please select a .tgz archive.' })
      return
    }
    setUploading(true)
    setProgress(0)
    try {
      const data = await uploadArchive(file, setProgress)
      setMessage({ type: 'success', text: data.duplicate ? 'Archive already imported; no duplicate records added.' : `Imported ${data.records_imported.toLocaleString()} records from ${data.files_processed} files.` })
      await refreshStats()
    } catch (err) {
      setMessage({ type: 'error', text: err.message })
    } finally {
      setUploading(false)
    }
  }

  const setFilter = (key, value) => setFilters(current => ({ ...current, [key]: value }))

  return (
    <div className="min-h-screen bg-[#07111f] text-slate-200">
      <aside className="fixed left-0 top-0 hidden h-screen w-60 border-r border-slate-800/80 bg-[#0a1524] p-5 md:block">
        <div className="mb-10 flex items-center gap-3">
          <div className="grid h-9 w-9 place-items-center rounded-lg bg-blue-500 text-white"><Icon name="database" /></div>
          <div><div className="font-semibold text-white">EventLens</div><div className="text-[11px] uppercase tracking-[0.18em] text-slate-500">Cyber analytics</div></div>
        </div>
        <nav className="space-y-2 text-sm">
          <button className="flex w-full items-center gap-3 rounded-lg bg-blue-500/10 px-3 py-2.5 text-left text-blue-300"><Icon name="grid" /> Event search</button>
          <button onClick={() => document.getElementById('archive')?.scrollIntoView()} className="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-left text-slate-400 hover:bg-slate-800/60"><Icon name="upload" /> Data import</button>
        </nav>
      </aside>

      <main className="md:ml-60">
        <header className="border-b border-slate-800/80 px-5 py-4 md:px-8">
          <div className="mx-auto flex max-w-[1500px] items-center justify-between">
            <div><h1 className="text-lg font-semibold text-white">Event Search</h1><p className="text-xs text-slate-500">Network and security log explorer</p></div>
            <div className="rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1 text-xs text-emerald-400">API operational</div>
          </div>
        </header>

        <div className="mx-auto max-w-[1500px] space-y-5 p-5 md:p-8">
          <section id="archive" className="grid gap-4 lg:grid-cols-[1.55fr_1fr]">
            <div className="rounded-xl border border-slate-800 bg-[#0d1927] p-5">
              <div className="mb-4 flex items-center justify-between"><div><h2 className="text-sm font-semibold text-white">Archive import</h2><p className="mt-1 text-xs text-slate-500">Upload an event log archive</p></div><span className="rounded-md border border-slate-700 px-2 py-1 text-[10px] text-slate-400">.TGZ</span></div>
              <div onDragOver={event => event.preventDefault()} onDrop={event => { event.preventDefault(); handleUpload(event.dataTransfer.files[0]) }} className="flex min-h-32 items-center justify-center rounded-lg border border-dashed border-slate-700 bg-slate-950/20 px-4 text-center">
                <div>
                  <div className="mx-auto mb-2 grid h-9 w-9 place-items-center rounded-full bg-blue-500/10 text-blue-400"><Icon name="upload" /></div>
                  {selectedFile ? <div className="text-sm text-slate-300">{selectedFile.name}<span className="ml-2 text-xs text-slate-500">{(selectedFile.size / 1024 / 1024).toFixed(2)} MB</span></div> : <p className="text-sm text-slate-400">Drag and drop the archive here</p>}
                  <button type="button" onClick={() => inputRef.current?.click()} disabled={uploading} className="mt-3 rounded-md bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-500 disabled:opacity-50">Browse files</button>
                  <input ref={inputRef} type="file" accept=".tgz" className="hidden" onChange={event => handleUpload(event.target.files[0])}/>
                  {uploading && <div className="mt-3 h-1.5 w-64 overflow-hidden rounded-full bg-slate-800"><div className="h-full bg-blue-500 transition-all" style={{ width: `${progress}%` }}/></div>}
                </div>
              </div>
              {message && <div className={`mt-3 rounded-md px-3 py-2 text-xs ${message.type === 'error' ? 'bg-red-500/10 text-red-300' : 'bg-emerald-500/10 text-emerald-300'}`}>{message.text}</div>}
            </div>
            <div className="grid grid-cols-2 gap-3">
              {[['Imported events', stats.event_count?.toLocaleString(), 'database'], ['Source files', stats.file_count?.toLocaleString(), 'grid'], ['Import status', stats.import_status?.replace('_', ' '), 'upload'], ['Invalid records', stats.invalid_records?.toLocaleString() || '0', 'search']].map(([label, value, icon]) => (
                <div key={label} className="rounded-xl border border-slate-800 bg-[#0d1927] p-4"><div className="mb-5 text-slate-500"><Icon name={icon} /></div><div className="text-xl font-semibold capitalize text-white">{value}</div><div className="mt-1 text-xs text-slate-500">{label}</div></div>
              ))}
            </div>
          </section>

          <section className="rounded-xl border border-slate-800 bg-[#0d1927] p-5">
            <div className="mb-5 flex items-center justify-between">
              <div><h2 className="text-sm font-semibold text-white">Search filters</h2><p className="mt-1 text-xs text-slate-500">{activeCount} active filter{activeCount === 1 ? '' : 's'} · Exact match, combined with AND</p></div>
              <button onClick={clearFilters} className="text-xs text-slate-400 hover:text-white">Clear filters</button>
            </div>
            {GROUPS.map(group => (
              <div key={group} className="mb-4 last:mb-0">
                <h3 className="mb-2 text-[10px] font-semibold uppercase tracking-[0.16em] text-slate-500">{group}</h3>
                <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-5">
                  {FILTERS.filter(item => item.group === group).map(field => (
                    <label key={field.key} className="block">
                      <span className="mb-1 block text-[11px] text-slate-400">{field.label}</span>
                      <input inputMode={field.numeric ? 'numeric' : 'text'} value={filters[field.key] || ''} onChange={event => setFilter(field.key, event.target.value)} placeholder={field.example} className="h-9 w-full rounded-md border border-slate-700/80 bg-[#09131f] px-3 text-xs text-slate-200 outline-none placeholder:text-slate-600 focus:border-blue-500"/>
                    </label>
                  ))}
                </div>
              </div>
            ))}
            <div className="mt-5 flex justify-end border-t border-slate-800 pt-4">
              <button onClick={() => runSearch(1)} disabled={loading} className="flex h-10 items-center gap-2 rounded-md bg-blue-600 px-5 text-xs font-semibold text-white hover:bg-blue-500 disabled:opacity-50"><Icon name="search" className="h-4 w-4"/>{loading ? 'Searching...' : 'Search events'}</button>
            </div>
          </section>

          <section className="overflow-hidden rounded-xl border border-slate-800 bg-[#0d1927]">
            <div className="flex items-center justify-between border-b border-slate-800 px-5 py-4">
              <div><h2 className="text-sm font-semibold text-white">Search results</h2><p className="mt-1 text-xs text-slate-500">{meta.total.toLocaleString()} matching events</p></div>
              {searched && <div className="rounded-md bg-slate-900 px-3 py-2 text-xs text-slate-400">Execution time <span className="ml-2 font-semibold text-blue-400">{meta.search_time_ms?.toFixed(3)} ms</span></div>}
            </div>
            {error && <div className="m-5 rounded-md border border-red-500/20 bg-red-500/10 px-4 py-3 text-sm text-red-300">{error}</div>}
            {loading ? <div className="grid min-h-48 place-items-center text-sm text-slate-500">Searching indexed events...</div> :
              results.length === 0 ? <div className="grid min-h-48 place-items-center text-center"><div><div className="mx-auto mb-3 grid h-10 w-10 place-items-center rounded-full bg-slate-800 text-slate-500"><Icon name="search"/></div><p className="text-sm text-slate-300">{searched ? 'No matching events found' : 'Run a search to view events'}</p><p className="mt-1 text-xs text-slate-500">{searched ? 'Try clearing or adjusting your filters.' : 'Populate any field above or search all events.'}</p></div></div> :
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="border-b border-slate-800 text-[10px] uppercase tracking-wider text-slate-500"><tr><th className="px-5 py-3">Source</th><th className="px-3 py-3">Source address</th><th className="px-3 py-3">Destination</th><th className="px-3 py-3">Ports</th><th className="px-3 py-3">Action</th><th className="px-3 py-3">Status</th><th className="px-5 py-3"/></tr></thead>
                  <tbody>{results.map((row, index) => (
                    <tr key={`${row.serialno}-${index}`} className="border-b border-slate-800/70 text-slate-300">
                      <td className="max-w-36 px-5 py-3"><div className="break-all text-slate-400">{row.source_filename}</div></td>
                      <td className="px-3 py-3 font-mono text-slate-200">{row.srcaddr}</td><td className="px-3 py-3 font-mono">{row.dstaddr}</td><td className="px-3 py-3 font-mono">{row.srcport} → {row.dstport}</td>
                      <td className="px-3 py-3"><span className={`rounded px-2 py-1 text-[10px] ${row.action === 'ACCEPT' ? 'bg-emerald-500/10 text-emerald-400' : 'bg-red-500/10 text-red-400'}`}>{row.action}</span></td><td className="px-3 py-3">{row.log_status}</td>
                      <td className="px-5 py-3 text-right"><button onClick={() => setExpanded(expanded === index ? null : index)} className="text-blue-400">{expanded === index ? 'Hide' : 'Details'}</button></td>
                    </tr>
                  ))}</tbody>
                </table>
                {results.map((row, index) => expanded === index && <div key={`detail-${index}`} className="grid border-b border-slate-800 bg-slate-950/20 p-5 sm:grid-cols-2 lg:grid-cols-4">
                  {[
                    ['serialno',row.serialno],['version',row.version],['account_id',row.account_id],['instance_id',row.instance_id],
                    ['srcaddr',row.srcaddr],['dstaddr',row.dstaddr],['srcport',row.srcport],['dstport',row.dstport],
                    ['protocol',row.protocol],['packets',row.packets],['bytes',row.bytes],['starttime',row.starttime],['endtime',row.endtime],['action',row.action],['log_status',row.log_status]
                  ].map(([label,value]) => <div key={label} className="border-b border-slate-800/50 px-2 py-2"><div className="text-[10px] uppercase text-slate-500">{label}</div><div className="mt-1 break-all font-mono text-xs text-slate-300">{value}</div></div>)}
                  <div className="px-2 py-2 sm:col-span-2"><div className="text-[10px] uppercase text-slate-500">source_filename</div><div className="mt-1 break-all font-mono text-xs text-slate-300">{row.source_filename}</div></div>
                </div>)}
              </div>}
            {meta.total_pages > 1 && <div className="flex items-center justify-between border-t border-slate-800 px-5 py-3 text-xs text-slate-400"><span>Page {meta.page} of {meta.total_pages}</span><div className="flex gap-2"><button disabled={meta.page <= 1} onClick={() => runSearch(meta.page - 1)} className="rounded border border-slate-700 px-3 py-1.5 disabled:opacity-40">Previous</button><button disabled={meta.page >= meta.total_pages} onClick={() => runSearch(meta.page + 1)} className="rounded border border-slate-700 px-3 py-1.5 disabled:opacity-40">Next</button></div></div>}
          </section>
        </div>
      </main>
    </div>
  )
}

export default App

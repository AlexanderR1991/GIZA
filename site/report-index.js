// The issue number is permanent. An issue can be inserted in any order.
export const issue = n => String(n).padStart(2,'0')
export const reportFile = entry => 'berichte/'+issue(entry.number)+'.html'
export const reportAnchor = entry => 'folge-'+issue(entry.number)
export const archiveURL = en => (en ? 'en.html' : 'index.html')+'#berichte'
export const fold = value => value.toLowerCase().normalize('NFD')
  .replace(/\p{Diacritic}/gu,'').replace(/ß/g,'ss').replace(/[’']/g,'')
export function matchesReport(entry,query) {
  const key = fold(query.trim())
  const number = key.match(/^(?:(?:folge|issue|#)\s*(\d+)|(\d{1,3}))$/)
  if (number) return entry.number===Number(number[1] || number[2])
  const terms = key.split(/\s+/)
  const values = [entry.date,issue(entry.number),...entry.title,...entry.summary,
    ...entry.topics.flat(),...(entry.keywords || []),'GIZA Folge Forschungsbericht Research report issue']
  const haystack = fold(values.join(' '))
  return terms.every(word => haystack.includes(word))
}

// Both sections use the same request, without coupling their rendering.
let request
export function getReports() {
  return request ??= loadReports()
}
async function loadReports() {
  const res = await fetch(new URL('./berichte.json',import.meta.url))
  if (!res.ok) throw new Error('berichte.json '+res.status)
  const entries = await res.json()
  return entries.sort((a,b) => b.number-a.number)
}

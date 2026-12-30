// The issue number is permanent. An issue can be inserted in any order.
export const issue = n => String(n).padStart(2,'0')
export const reportFile = entry => 'berichte/'+issue(entry.number)+'.html'
export const reportAnchor = entry => 'folge-'+issue(entry.number)
export const archiveURL = en => en ? 'reports.html' : 'berichte.html'
export const fold = value => value.toLowerCase().normalize('NFD')
  .replace(/\p{Diacritic}/gu,'').replace(/ß/g,'ss').replace(/[’']/g,'')
export function matchesReport(entry,query) {
  const terms = fold(query.trim()).replace(/^(folge|issue|#)\s*(?=\d)/,'').split(/\s+/)
  const values = [entry.date,...entry.title,...entry.summary,
    ...entry.topics.flat(),...(entry.keywords || []),'GIZA Folge Forschungsbericht Research report issue']
  const haystack = fold(values.join(' '))
  return terms.every(word => /^\d{1,3}$/.test(word) ? Number(word)===entry.number : haystack.includes(word))
}

export async function getReports() {
  const res = await fetch(new URL('./berichte.json',import.meta.url))
  if (!res.ok) throw new Error('berichte.json '+res.status)
  const entries = await res.json()
  return entries.sort((a,b) => b.number-a.number)
}

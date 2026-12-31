const API_BASE = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api').replace(/\/$/, '')

async function readJson(response) {
  let data
  try {
    data = await response.json()
  } catch {
    throw new Error('The server returned an invalid response.')
  }
  if (!response.ok) {
    throw new Error(data.error || data.detail || 'Request failed.')
  }
  return data
}

export async function getStats() {
  const response = await fetch(`${API_BASE}/events/stats/`)
  return readJson(response)
}

export async function uploadArchive(file, onProgress) {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest()
    xhr.open('POST', `${API_BASE}/events/upload/`)
    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable) onProgress?.(Math.round((event.loaded / event.total) * 100))
    }
    xhr.onload = () => {
      let data
      try { data = JSON.parse(xhr.responseText) } catch {
        reject(new Error('The server returned an invalid response.'));
        return
      }
      if (xhr.status >= 200 && xhr.status < 300) resolve(data)
      else reject(new Error(data.error || 'Upload failed.'))
    }
    xhr.onerror = () => reject(new Error('Network interruption during upload.'))
    const form = new FormData()
    form.append('file', file)
    xhr.send(form)
  })
}

export async function searchEvents(filters, page = 1, pageSize = 25) {
  const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) })
  Object.entries(filters).forEach(([key, value]) => {
    if (String(value).trim()) params.set(key, String(value).trim())
  })
  const response = await fetch(`${API_BASE}/events/search/?${params}`)
  return readJson(response)
}

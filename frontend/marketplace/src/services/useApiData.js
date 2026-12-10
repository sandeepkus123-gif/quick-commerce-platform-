import { useEffect, useState } from 'react'
import { apiRequest } from './api.js'

export default function useApiData(path, accessToken) {
  const [result, setResult] = useState(null)

  useEffect(() => {
    if (!path) return
    const request = new AbortController()
    apiRequest(path, { accessToken, signal: request.signal })
      .then((data) => {
        if (!request.signal.aborted) setResult({ path, accessToken, data })
      })
      .catch((error) => {
        if (!request.signal.aborted) {
          setResult({ path, accessToken, error: error.message, status: error.status })
        }
      })
    return () => request.abort()
  }, [path, accessToken])

  if (!path) return { data: null, loading: false, error: '' }
  if (result?.path !== path || result.accessToken !== accessToken) {
    return { data: null, loading: true, error: '' }
  }
  return { data: result.data, loading: false, error: result.error, status: result.status }
}

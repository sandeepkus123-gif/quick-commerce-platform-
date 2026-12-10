import { useEffect } from 'react'

export default function PageRedirect({ to, children }) {
  useEffect(() => {
    window.location.replace(to)
  }, [to])

  return <p role="status"><a href={to}>{children}</a></p>
}

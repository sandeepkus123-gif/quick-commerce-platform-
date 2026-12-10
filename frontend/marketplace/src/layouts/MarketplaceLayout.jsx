import SiteHeader from '../components/SiteHeader.jsx'

export default function MarketplaceLayout({ children }) {
  return (
    <div className="site-shell">
      <SiteHeader />
      <main id="main-content">{children}</main>
    </div>
  )
}

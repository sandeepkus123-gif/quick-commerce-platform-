import MarketplaceLayout from './layouts/MarketplaceLayout.jsx'
import AccountPage from './pages/AccountPage.jsx'
import AdminPage from './pages/AdminPage.jsx'
import CartPage from './pages/CartPage.jsx'
import CatalogPage from './pages/CatalogPage.jsx'
import HomePage from './pages/HomePage.jsx'
import LoginPage from './pages/LoginPage.jsx'
import OrderHistoryPage from './pages/OrderHistoryPage.jsx'
import ProductPage from './pages/ProductPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'
import VendorPage from './pages/VendorPage.jsx'
import VendorRegistrationPage from './pages/VendorRegistrationPage.jsx'

const comparisonUrl = 'http://127.0.0.1:8000/comparison'

const pages = {
  login: LoginPage,
  register: RegisterPage,
  account: AccountPage,
  admin: AdminPage,
  catalog: CatalogPage,
  product: ProductPage,
  cart: CartPage,
  orders: OrderHistoryPage,
  vendor: VendorPage,
  vendorRegistration: VendorRegistrationPage,
}

export default function App({ page }) {
  const Page = pages[page] ?? HomePage

  return (
    <MarketplaceLayout>
      <Page comparisonUrl={comparisonUrl} />
    </MarketplaceLayout>
  )
}

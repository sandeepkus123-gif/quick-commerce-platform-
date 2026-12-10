import groceries from '../assets/grocery-hero.png'

export default function AuthLayout({ title, children }) {
  return (
    <section className="auth-panel" aria-labelledby="auth-title">
      <div className="auth-content">
        <h1 id="auth-title">{title}</h1>
        {children}
      </div>
      <img className="auth-photo" src={groceries} alt="" />
    </section>
  )
}

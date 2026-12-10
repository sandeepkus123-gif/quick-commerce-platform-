import groceries from '../assets/grocery-hero.png'

export default function HomePage({ comparisonUrl }) {
  return (
    <section className="hero" aria-labelledby="home-title">
      <div className="hero-content">
        <h1 id="home-title">Find a better price for your groceries.</h1>
        <p>
          Search your everyday essentials and compare prices and availability
          across quick-commerce platforms.
        </p>
        <a className="comparison-link" href={comparisonUrl}>
          Compare grocery prices <span aria-hidden="true">↗</span>
        </a>
      </div>
      <img
        className="hero-photo"
        src={groceries}
        alt="Fresh produce and everyday groceries in a paper bag"
        width="1200"
        height="900"
      />
    </section>
  )
}

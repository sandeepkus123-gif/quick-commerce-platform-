import { useState } from 'react'

export default function ProductImage({ product }) {
  const [failedUrl, setFailedUrl] = useState(null)

  return (
    <div className="product-image">
      {product.image_url && failedUrl !== product.image_url ? (
        <img
          src={product.image_url}
          alt={product.name}
          loading="lazy"
          onError={() => setFailedUrl(product.image_url)}
        />
      ) : <span>No image available</span>}
    </div>
  )
}

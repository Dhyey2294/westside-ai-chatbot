const ProductCard = ({ product, onClick }) => {
  return (
    <div 
      className="flex-shrink-0 w-[160px] bg-white rounded-xl border border-gray-100 overflow-hidden transition-all duration-300 hover:shadow-lg cursor-pointer"
      onClick={() => onClick(product)}
    >
      <div className="relative h-[180px] bg-gray-50 overflow-hidden">
        <img 
          src={product?.image || "https://placehold.co/160x180?text=No+Image"} 
          alt={product?.title || product?.name || "Product"}
          className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
          onError={(e) => { e.target.src = "https://placehold.co/160x180?text=Image+Not+Found" }}
        />
        {product.discount && (
          <div className="absolute top-2 left-2 px-1.5 py-0.5 bg-black text-white text-[8px] font-black uppercase tracking-tighter rounded-sm">
            {product.discount}
          </div>
        )}
      </div>
      
      <div className="p-3">
        <div className="mb-1">
            <h3 className="text-xs font-bold text-gray-900 line-clamp-1 truncate">{product?.name || "Product"}</h3>
            <p className="text-md font-black text-gray-900 mt-0.5">₹{Math.round(product?.price)}</p>
        </div>
        <p className="text-[9px] font-bold text-gray-400 capitalize tracking-tight truncate">
            {product.brand || "Westside"}
        </p>
        <button 
            className="w-full mt-2 py-1.5 bg-black text-white text-[10px] font-bold rounded-lg hover:bg-gray-800 transition-all active:scale-95"
            onClick={(e) => {
                e.stopPropagation();
                if (product?.url) {
                    window.open(product.url, "_blank");
                }
            }}
        >
          View
        </button>
      </div>
    </div>
  );
};

export default ProductCard;

import React, { useState, useMemo } from 'react';
import ProductCard from "./ProductCard";
import ProductModal from "./ProductModal";

const ProductGrid = ({ products, isLoading }) => {
  const [sortBy, setSortBy] = useState("default");
  const [selectedProduct, setSelectedProduct] = useState(null);

  const sortedProducts = useMemo(() => {
    if (!products) return [];
    const p = [...products];
    if (sortBy === "low-high") {
      return p.sort((a, b) => a.price - b.price);
    } else if (sortBy === "high-low") {
      return p.sort((a, b) => b.price - a.price);
    }
    return p;
  }, [products, sortBy]);

  const SkeletonCard = () => (
    <div className="bg-white rounded-2xl border border-gray-50 overflow-hidden animate-pulse">
      <div className="aspect-[4/5] bg-gray-100"></div>
      <div className="p-5 space-y-3">
        <div className="h-4 bg-gray-100 rounded w-3/4"></div>
        <div className="h-6 bg-gray-100 rounded w-1/4"></div>
        <div className="h-10 bg-gray-100 rounded w-full mt-4"></div>
      </div>
    </div>
  );

  return (
    <div className="h-full flex flex-col bg-white rounded-3xl border border-gray-100 shadow-xl overflow-hidden relative">
      <div className="p-8 border-b border-gray-50 flex items-center justify-between bg-white/50 backdrop-blur-sm sticky top-0 z-10">
        <div>
          <h2 className="text-2xl font-black text-gray-900 tracking-tight uppercase">
            {isLoading ? "Fetching Curated Vibes..." : (products.length > 0 ? "Recommended For You" : "New Arrivals")}
          </h2>
          <p className="text-sm text-gray-400 mt-1">
            {isLoading ? "Our AI is browsing the vault" : (products.length > 0 ? `Found ${products.length} exclusive matches` : "Explore our premium catalog")}
          </p>
        </div>
        
        <div className="flex gap-2">
          <select 
            className="px-4 py-2.5 bg-gray-50 border border-gray-100 text-sm font-bold rounded-full focus:outline-none focus:ring-2 focus:ring-black appearance-none cursor-pointer hover:bg-gray-100 transition-colors pr-10 relative shadow-sm"
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
          >
            <option value="default">Sort by</option>
            <option value="low-high">Price: Low to High</option>
            <option value="high-low">Price: High to Low</option>
          </select>
        </div>
      </div>
      
      <div className="flex-1 overflow-y-auto p-8 scroll-smooth scrollbar-hide bg-[#fafafa]/30">
        {isLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-2 xl:grid-cols-3 gap-8 pb-10">
             {[1, 2, 3, 4, 5, 6].map((i) => <SkeletonCard key={i} />)}
          </div>
        ) : sortedProducts.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-2 xl:grid-cols-3 gap-8 pb-10 animate-in fade-in slide-in-from-bottom-5 duration-500">
             {sortedProducts.map((product, idx) => (
               <ProductCard key={idx} product={product} onClick={setSelectedProduct} />
             ))}
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center h-full text-gray-400">
             <div className="w-24 h-24 bg-gray-50 rounded-full flex items-center justify-center mb-6">
                <svg xmlns="http://www.w3.org/2000/svg" className="h-10 w-10 opacity-20" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
                </svg>
             </div>
             <p className="text-lg font-black text-gray-900 uppercase tracking-tight">Personalize Your Search</p>
             <p className="text-sm mt-1 text-gray-400">Try asking "I need something premium for a wedding"</p>
          </div>
        )}
      </div>

      {/* Product Detail Modal */}
      <ProductModal 
        product={selectedProduct} 
        onClose={() => setSelectedProduct(null)} 
      />
    </div>
  );
};

export default ProductGrid;

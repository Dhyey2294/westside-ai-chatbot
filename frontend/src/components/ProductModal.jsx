import React from 'react';

const ProductModal = ({ product, onClose }) => {
  if (!product) return null;

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 sm:p-6 transition-all duration-300">
      {/* Backdrop */}
      <div 
        className="absolute inset-0 bg-black/60 backdrop-blur-sm animate-in fade-in duration-300"
        onClick={onClose}
      ></div>
      
      {/* Modal Content */}
      <div className="relative bg-white w-full max-w-4xl max-h-[90vh] rounded-[2.5rem] shadow-2xl overflow-hidden flex flex-col md:flex-row animate-in zoom-in-95 slide-in-from-bottom-10 duration-500 ease-out">
        {/* Close Button */}
        <button 
          onClick={onClose}
          className="absolute top-6 right-6 z-10 p-2 bg-white/80 backdrop-blur-md rounded-full shadow-md text-gray-900 hover:rotate-90 transition-all duration-300"
        >
          <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>

        {/* Image Section */}
        <div className="md:w-1/2 h-64 md:h-auto overflow-hidden bg-gray-50">
          <img 
            src={product.image || "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&q=80&w=800"} 
            alt={product.title || product.name}
            className="w-full h-full object-cover transition-transform duration-700 hover:scale-110"
          />
        </div>

        {/* Info Section */}
        <div className="md:w-1/2 p-8 md:p-12 flex flex-col overflow-y-auto">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-4">
              <span className="px-3 py-1 bg-indigo-50 text-indigo-600 text-[10px] font-black uppercase tracking-widest rounded-full">
                {product.brand || "Westside Exclusive"}
              </span>
              {product.availability ? (
                <span className="px-3 py-1 bg-green-50 text-green-600 text-[10px] font-black uppercase tracking-widest rounded-full">In Stock</span>
              ) : (
                <span className="px-3 py-1 bg-red-50 text-red-600 text-[10px] font-black uppercase tracking-widest rounded-full">Out of Stock</span>
              )}
            </div>
            
            <h2 className="text-3xl md:text-4xl font-black text-gray-900 tracking-tight mb-4 leading-tight">
              {product.title || product.name}
            </h2>
            
            <p className="text-3xl font-black text-indigo-600 mb-6">
              ₹{Math.round(product.price)}
            </p>
            
            <div className="space-y-6">
              <div>
                <h4 className="text-xs font-bold uppercase tracking-widest text-gray-400 mb-2">Description</h4>
                <p className="text-gray-600 leading-relaxed">
                  Elevate your style with this premium curated piece from Westside. Crafted with attention to detail and high-quality materials, this {product.category || "item"} is designed for both comfort and sophistication.
                  {product.gender && ` Specifically tailored for ${product.gender.toLowerCase()}'s fashion needs.`}
                </p>
              </div>
              
              <div className="grid grid-cols-2 gap-4">
                <div className="p-4 bg-gray-50 rounded-2xl">
                    <span className="block text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Category</span>
                    <span className="font-bold text-gray-900">{product.category || "Lifestyle"}</span>
                </div>
                <div className="p-4 bg-gray-50 rounded-2xl">
                    <span className="block text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Gender</span>
                    <span className="font-bold text-gray-900">{product.gender || "Unisex"}</span>
                </div>
              </div>
            </div>
          </div>

          <div className="mt-10 flex gap-4">
            <button className="flex-1 py-4 bg-black text-white font-black rounded-2xl hover:bg-gray-800 hover:shadow-xl hover:shadow-black/20 hover:-translate-y-0.5 transition-all duration-300">
              Add to Bag
            </button>
            <button className="p-4 border-2 border-gray-100 rounded-2xl hover:bg-gray-50 transition-colors">
              <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6 text-gray-400 hover:text-red-500 transition-colors" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
              </svg>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProductModal;

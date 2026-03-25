const Navbar = () => {
  return (
    <nav className="sticky top-0 z-50 w-full bg-white/80 backdrop-blur-md border-b border-gray-100 px-6 py-4 flex items-center justify-between shadow-sm">
      <div className="flex items-center gap-2">
        <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center">
          <span className="text-white font-bold text-xs">W</span>
        </div>
        <h1 className="text-xl font-bold tracking-tight text-gray-900">WESTSIDE <span className="text-indigo-600">AI</span></h1>
      </div>
      
      <div className="flex items-center gap-6">
        <button className="text-gray-600 hover:text-indigo-600 font-medium transition-colors">
          Shop
        </button>
        <button className="text-gray-600 hover:text-indigo-600 font-medium transition-colors">
          Collections
        </button>
        <div className="h-4 w-[1px] bg-gray-200 mx-1"></div>
        <div className="flex items-center gap-4">
          <button className="p-2 text-gray-500 hover:bg-gray-50 rounded-full transition-all relative">
            <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
            </svg>
            <span className="absolute top-1 right-1 w-2 h-2 bg-indigo-600 rounded-full border-2 border-white"></span>
          </button>
          <button className="flex items-center gap-2 px-3 py-1.5 border border-gray-200 rounded-full hover:border-indigo-200 hover:bg-indigo-50/30 transition-all">
            <div className="w-6 h-6 bg-gray-100 rounded-full overflow-hidden">
               <svg xmlns="http://www.w3.org/2000/svg" className="h-full w-full text-gray-400" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clipRule="evenodd" />
              </svg>
            </div>
            <span className="text-sm font-medium text-gray-700">Account</span>
          </button>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;

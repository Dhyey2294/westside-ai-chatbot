const Navbar = () => {
  return (
    <nav className="sticky top-0 z-50 w-full bg-white/80 backdrop-blur-md border-b border-gray-100 px-6 py-4 flex items-center justify-between shadow-sm">
      <div className="flex items-center gap-2">
        <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center">
          <span className="text-white font-bold text-xs">W</span>
        </div>
        <h1 className="text-xl font-bold tracking-tight text-gray-900">WESTSIDE <span className="text-indigo-600">AI</span></h1>
      </div>
      
      {/* Removed right-side items as per request */}

    </nav>
  );
};

export default Navbar;

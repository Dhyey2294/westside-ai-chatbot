const InputBox = ({ value, onChange, onSend, disabled }) => {
  return (
    <div className="px-4 py-3 bg-transparent border-t border-gray-100/50">
      <div className="max-w-3xl mx-auto relative flex items-center">
        <input 
          type="text" 
          value={value}
          onChange={onChange}
          disabled={disabled}
          placeholder="Ask for products..." 
          className="w-full pl-6 pr-14 py-4 bg-white border border-gray-100 rounded-[20px] focus:outline-none focus:ring-1 focus:ring-black/10 transition-all text-[15px] placeholder:text-gray-400"
          onKeyDown={(e) => e.key === 'Enter' && onSend()}
        />
        <button 
          onClick={onSend}
          disabled={disabled || !value.trim()}
          className="absolute right-2 p-2.5 bg-black text-white rounded-full hover:bg-gray-800 disabled:bg-gray-200 transition-all shadow-sm"
        >
          <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 10l7-7m0 0l7 7m-7-7v18" />
          </svg>
        </button>
      </div>
    </div>
  );
};

export default InputBox;

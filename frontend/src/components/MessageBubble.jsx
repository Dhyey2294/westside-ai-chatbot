const MessageBubble = ({ message, sender }) => {
  const isUser = sender === "user";
  
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-6 px-2 items-end gap-3`}>
      {!isUser && (
        <div className="w-8 h-8 rounded-full bg-black flex items-center justify-center flex-shrink-0 mb-1">
          <span className="text-[10px] font-bold text-white">WA</span>
        </div>
      )}
      <div className={`max-w-[80%] px-5 py-3 rounded-[20px] text-[15px] transition-all duration-200 ${
        isUser 
          ? 'bg-black text-white rounded-br-none' 
          : 'bg-[#F0F0F0] text-black rounded-bl-none'
      }`}>
        <p className="leading-relaxed whitespace-pre-wrap">{message}</p>
      </div>
    </div>
  );
};

export default MessageBubble;

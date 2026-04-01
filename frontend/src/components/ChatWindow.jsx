import React, { useState, useEffect, useRef } from 'react';
import MessageBubble from "./MessageBubble";
import ProductCard from "./ProductCard";
import InputBox from "./InputBox";
import { sendMessage } from "../services/api";

const SUGGESTED_PROMPTS = [
  { label: "Show black shirts", query: "Show me some black shirts" },
  { label: "Under ₹2000", query: "Show me products under 2000" },
  { label: "Best outfits", query: "Suggest some best outfits for men" }
];

const ChatWindow = ({ onProductsUpdate, setProductsLoading }) => {
  const [messages, setMessages] = useState([
    { text: "Hello! Welcome to Westside! 👋 I'm your personal shopping assistant. How can I help you today?", sender: "bot", products: [] }
  ]);
  const [inputValue, setInputValue] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSend = async (customQuery) => {
    const query = typeof customQuery === 'string' ? customQuery : inputValue.trim();
    if (!query || isLoading) return;

    // Add user message
    setMessages(prev => [...prev, { text: query, sender: "user" }]);
    setInputValue("");
    setIsLoading(true);
    if (setProductsLoading) setProductsLoading(true);

    try {
      const data = await sendMessage(query);
      console.log("DEBUG: Received data from backend:", data);
      
      // Update messages with bot response
      const botMessage = data.message || data.answer || "No response";
      const products = data.products || [];
      setMessages(prev => [...prev, { text: botMessage, sender: "bot", products: products }]);
      
      // Update products in parent component (Backward compatibility if needed, though grid is removed)
      if (onProductsUpdate) {
        onProductsUpdate(products);
      }
    } catch (error) {
      console.error('Chat error:', error);
      setMessages(prev => [...prev, { text: "Something went wrong. Please try again later.", sender: "bot" }]);
    } finally {
      setIsLoading(false);
      if (setProductsLoading) setProductsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full bg-[#FAFAFA] overflow-hidden animate-in fade-in duration-500">
      {/* Header */}
      <div className="px-4 pt-2 pb-4 md:px-6 md:pt-2 md:pb-5 flex items-start justify-between bg-transparent sticky top-0 z-10">
        <div className="flex items-center gap-3">
            <div className={`w-2 h-2 ${isLoading ? 'bg-indigo-500 animate-pulse' : 'bg-green-500'} rounded-full`}></div>
            <h3 className="text-sm font-black text-gray-900 uppercase tracking-tighter">Westside Assistant</h3>
        </div>
        <button 
            onClick={() => setMessages([{ text: "History cleared. How can I assist you now?", sender: "bot" }])}
            className="text-[10px] font-black text-gray-400 hover:text-black uppercase tracking-widest transition-colors"
        >
            Clear
        </button>
      </div>
      
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-4 py-6 space-y-4 scroll-smooth bg-[#fdfdfd]/50">
        {messages.map((msg, idx) => (
          <div key={idx} className="animate-in fade-in slide-in-from-bottom-2 duration-300">
            <MessageBubble message={msg.text} sender={msg.sender} />
            
            {msg.sender === "bot" && msg.products && msg.products.length > 0 && (
              <div className="ml-11 mb-6 flex gap-3 overflow-x-auto no-scrollbar pb-2">
                {msg.products.map((product, pIdx) => (
                  <ProductCard 
                    key={pIdx} 
                    product={product} 
                    onClick={(p) => window.open(p.url, '_blank')}
                  />
                ))}
              </div>
            )}
          </div>
        ))}
        {isLoading && (
          <div className="flex justify-start mb-4 px-2 animate-in fade-in duration-300">
            <div className="bg-gray-100 text-black px-4 py-3 rounded-2xl rounded-tl-none text-sm flex gap-1 items-center">
              <span className="w-1 h-1 bg-gray-400 rounded-full animate-bounce"></span>
              <span className="w-1 h-1 bg-gray-400 rounded-full animate-bounce [animation-delay:0.2s]"></span>
              <span className="w-1 h-1 bg-gray-400 rounded-full animate-bounce [animation-delay:0.4s]"></span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>
      
      {/* Footer Area */}
      <div className="border-t border-gray-50 bg-white">
        {/* Suggested Prompts */}
        {!isLoading && messages.length < 5 && (
            <div className="flex gap-2 overflow-x-auto p-4 pb-0 no-scrollbar">
                {SUGGESTED_PROMPTS.map((prompt, i) => (
                    <button 
                        key={i}
                        onClick={() => handleSend(prompt.query)}
                        className="whitespace-nowrap px-4 py-2 bg-gray-50 hover:bg-black hover:text-white border border-gray-100 rounded-full text-[11px] font-bold text-gray-600 transition-all active:scale-95 shadow-sm"
                    >
                        {prompt.label}
                    </button>
                ))}
            </div>
        )}

        <InputBox 
            value={inputValue} 
            onChange={(e) => setInputValue(e.target.value)} 
            onSend={() => handleSend()}
            disabled={isLoading}
        />
      </div>
    </div>
  );
};

export default ChatWindow;

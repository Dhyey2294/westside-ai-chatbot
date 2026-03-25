import React from 'react';
import ChatWindow from "../components/ChatWindow";

const Home = () => {
  return (
    <div className="flex h-[calc(100vh-73px)] w-full bg-[#FAFAFA] overflow-hidden justify-center overflow-y-auto">
      <div className="w-full max-w-[800px] h-full flex flex-col p-4 md:p-6">
        <ChatWindow />
      </div>
    </div>
  );
};

export default Home;

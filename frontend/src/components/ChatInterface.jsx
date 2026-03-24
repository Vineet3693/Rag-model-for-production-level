import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '../hooks/useAuth';
import { useChatStore } from '../hooks/useChat';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import FeedbackButton from './FeedbackButton';

function ChatInterface() {
  const [input, setInput] = useState('');
  const { user } = useAuth();
  const { messages, isLoading, sendMessage } = useChatStore();
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim() || !user) return;
    
    await sendMessage(input.trim(), user.uid);
    setInput('');
  };

  return (
    <div className="chat-container flex flex-col h-[calc(100vh-200px)]">
      <div className="flex-1 overflow-y-auto mb-4 space-y-4">
        {messages.length === 0 ? (
          <div className="text-center text-gray-500 mt-20">
            <h2 className="text-2xl font-semibold mb-2">Welcome to Enterprise RAG</h2>
            <p>Ask questions about your documents to get AI-powered answers.</p>
          </div>
        ) : (
          messages.map((msg, idx) => (
            <div key={idx} className={`message-${msg.role}`}>
              <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
              {msg.sources && msg.sources.length > 0 && (
                <div className="mt-2 text-sm text-gray-600">
                  <strong>Sources:</strong>
                  <ul className="list-disc ml-4">
                    {msg.sources.map((source, i) => (
                      <li key={i}>{source.document} - Page {source.page}</li>
                    ))}
                  </ul>
                </div>
              )}
              {msg.role === 'assistant' && msg.queryId && (
                <FeedbackButton queryId={msg.queryId} />
              )}
            </div>
          ))
        )}
        {isLoading && (
          <div className="message-assistant">
            <div className="animate-pulse">Thinking...</div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a question..."
          className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          disabled={isLoading}
        />
        <button type="submit" className="btn-primary" disabled={isLoading || !input.trim()}>
          Send
        </button>
      </form>
    </div>
  );
}

export default ChatInterface;

import { useState, useEffect, useRef } from 'react';
import './App.css';

const API_BASE_URL = 'http://127.0.0.1:8000';

function App() {
  const [messages, setMessages] = useState([
    { text: "Hello! I am your virtual payment assistant. To get started, could you please provide your Account ID?", sender: 'agent' }
  ]);
  const [inputText, setInputText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionEnded, setSessionEnded] = useState(false);
  const [sessionId, setSessionId] = useState('');
  const messagesEndRef = useRef(null);

  // Generate a unique session ID on mount
  useEffect(() => {
    let id = localStorage.getItem('payment_session_id');
    if (!id) {
      id = crypto.randomUUID();
      localStorage.setItem('payment_session_id', id);
    }
    setSessionId(id);
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSend = async () => {
    if (!inputText.trim() || sessionEnded || isLoading) return;

    const userMessage = inputText.trim();
    setInputText('');
    setMessages(prev => [...prev, { text: userMessage, sender: 'user' }]);
    setIsLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId, message: userMessage })
      });

      const data = await response.json();

      if (response.ok) {
        setMessages(prev => [...prev, { text: data.message, sender: 'agent' }]);
        if (data.session_ended) {
          setSessionEnded(true);
        }
      } else {
        setMessages(prev => [...prev, { text: "System error. Please try again later.", sender: 'agent' }]);
      }
    } catch (error) {
      setMessages(prev => [...prev, { text: "Network error. Cannot reach the server.", sender: 'agent' }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSend();
    }
  };

  const handleReset = async () => {
    try {
      await fetch(`${API_BASE_URL}/api/reset`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId })
      });
      setMessages([{ text: "Hello! I am your virtual payment assistant. To get started, could you please provide your Account ID?", sender: 'agent' }]);
      setSessionEnded(false);
      setInputText('');
    } catch (error) {
      alert("Failed to reset session.");
    }
  };

  return (
    <div className="chat-container">
      <div className="chat-header">
        <h2>Payment Assistant</h2>
        <button className="reset-btn" onClick={handleReset}>Restart Session</button>
      </div>
      
      <div className="chat-messages">
        {messages.map((msg, index) => (
          <div key={index} className={`message ${msg.sender}`}>
            {msg.text}
          </div>
        ))}
        {isLoading && <div className="typing-indicator">Agent is typing...</div>}
        <div ref={messagesEndRef} />
      </div>
      
      <div className="chat-input-area">
        <input 
          type="text" 
          className="chat-input" 
          placeholder={sessionEnded ? "Session ended. Please restart." : "Type your message here..."}
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          onKeyDown={handleKeyPress}
          disabled={isLoading || sessionEnded}
        />
        <button 
          className="send-btn" 
          onClick={handleSend}
          disabled={isLoading || sessionEnded || !inputText.trim()}
        >
          Send
        </button>
      </div>
    </div>
  );
}

export default App;
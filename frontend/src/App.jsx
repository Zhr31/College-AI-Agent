import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { Upload, MessageSquare, BookOpen, Send, Loader2, CheckCircle2, AlertCircle } from 'lucide-react';
import './App.css';

// Dynamic API URL so it works from iPhone/other devices on the same network
const API_BASE_URL = `http://${window.location.hostname}:8000`;

function App() {
  const [courseName, setCourseName] = useState('');
  const [sessionName, setSessionName] = useState('');
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [chatQuery, setChatQuery] = useState('');
  const [chatHistory, setChatHistory] = useState([]);
  const [chatLoading, setChatLoading] = useState(false);

  // Ref for auto-scrolling chat
  const chatEndRef = useRef(null);

  // Auto-scroll chat to bottom whenever chatHistory or chatLoading changes
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory, chatLoading]);

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file || !courseName || !sessionName) return;

    setLoading(true);
    setError(null);
    const formData = new FormData();
    formData.append('course_name', courseName);
    formData.append('session_name', sessionName);
    formData.append('file', file);

    try {
      const response = await axios.post(`${API_BASE_URL}/process-material`, formData);
      setResult(response.data);
      setChatHistory([{ role: 'assistant', content: 'Halo! Saya sudah memproses materi Anda. Anda bisa bertanya tentang isi materi tersebut di sini.' }]);
    } catch (error) {
      console.error('Error processing material:', error);
      const errorMsg = error.response?.data?.detail || 'Gagal memproses materi. Pastikan backend sudah jalan dan API Key sudah diset.';
      setError(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const handleChat = async (e) => {
    e.preventDefault();
    if (!chatQuery || !result) return;

    const userMsg = { role: 'user', content: chatQuery };
    setChatHistory([...chatHistory, userMsg]);
    setChatQuery('');
    setChatLoading(true);

    try {
      const formData = new FormData();
      // Use full text content for richer AI context, fallback to mini_resume
      formData.append('context', result.text_content || result.mini_resume);
      formData.append('query', chatQuery);

      const response = await axios.post(`${API_BASE_URL}/chat`, formData);
      setChatHistory(prev => [...prev, { role: 'assistant', content: response.data.response }]);
    } catch (error) {
      console.error('Error in chat:', error);
      setChatHistory(prev => [...prev, { role: 'assistant', content: 'Maaf, terjadi kesalahan saat menghubungi AI.' }]);
    } finally {
      setChatLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header style={{ textAlign: 'center', marginBottom: '3rem' }}>
        <h1>College AI Agent</h1>
        <p style={{ color: 'var(--text-muted)' }}>Manage, Summarize & Discuss your University Materials</p>
      </header>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(350px, 1fr))', gap: '2rem' }}>
        {/* Upload Section */}
        <div className="card animate-fade-in">
          <h2><Upload size={20} style={{ marginRight: '0.5rem' }} /> Upload Materi</h2>
          <form onSubmit={handleUpload}>
            <div className="input-group">
              <label>Nama Mata Kuliah</label>
              <input
                type="text"
                placeholder="Contoh: Pemrograman Web"
                value={courseName}
                onChange={(e) => setCourseName(e.target.value)}
                required
              />
            </div>
            <div className="input-group">
              <label>Sesi / Nama Materi</label>
              <input
                type="text"
                placeholder="Contoh: Sesi 1 - Intro React"
                value={sessionName}
                onChange={(e) => setSessionName(e.target.value)}
                required
              />
            </div>
            <div className="input-group">
              <label>File (PDF, DOCX, PPTX) - Maks 10MB</label>
              <input
                type="file"
                onChange={(e) => { setFile(e.target.files[0]); setError(null); }}
                accept=".pdf,.docx,.pptx"
                required
              />
            </div>
            <button type="submit" className="btn" disabled={loading} style={{ width: '100%' }}>
              {loading ? <><Loader2 className="animate-spin" size={18} /> Memproses...</> : 'Proses Materi'}
            </button>
          </form>

          {/* Error Message */}
          {error && (
            <div className="error-message">
              <p style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <AlertCircle size={18} /> {error}
              </p>
            </div>
          )}

          {/* Success Message */}
          {result && (
            <div style={{ marginTop: '1.5rem', padding: '1rem', background: 'rgba(34, 197, 94, 0.1)', borderRadius: '0.75rem', border: '1px solid rgba(34, 197, 94, 0.2)' }}>
              <p style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#4ade80' }}>
                <CheckCircle2 size={18} /> Berhasil diupload ke GDrive!
              </p>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.5rem' }}>
                Folder: {result.folder_name}
              </p>
            </div>
          )}
        </div>

        {/* Mini Resume Section */}
        {result && (
          <div className="card animate-fade-in">
            <h2><BookOpen size={20} style={{ marginRight: '0.5rem' }} /> Mini Resume</h2>
            <div style={{ maxHeight: '400px', overflowY: 'auto', paddingRight: '1rem', whiteSpace: 'pre-wrap', fontSize: '0.95rem' }}>
              {result.mini_resume}
            </div>
          </div>
        )}

        {/* Chat Section */}
        <div className="card animate-fade-in" style={{ gridColumn: result ? '1 / -1' : 'auto' }}>
          <h2><MessageSquare size={20} style={{ marginRight: '0.5rem' }} /> Diskusi Materi</h2>
          <div style={{ height: '300px', overflowY: 'auto', marginBottom: '1.5rem', padding: '1rem', background: 'rgba(15, 23, 42, 0.3)', borderRadius: '1rem' }}>
            {chatHistory.length === 0 ? (
              <p style={{ color: 'var(--text-muted)', textAlign: 'center', marginTop: '5rem' }}>
                Upload materi terlebih dahulu untuk memulai diskusi.
              </p>
            ) : (
              chatHistory.map((msg, idx) => (
                <div key={idx} style={{
                  marginBottom: '1rem',
                  textAlign: msg.role === 'user' ? 'right' : 'left'
                }}>
                  <div style={{
                    display: 'inline-block',
                    padding: '0.75rem 1rem',
                    borderRadius: '1rem',
                    background: msg.role === 'user' ? 'var(--primary)' : 'var(--bg-card)',
                    maxWidth: '80%',
                    border: msg.role === 'assistant' ? '1px solid var(--border)' : 'none',
                    whiteSpace: 'pre-wrap',
                    textAlign: 'left'
                  }}>
                    {msg.content}
                  </div>
                </div>
              ))
            )}
            {chatLoading && <Loader2 className="animate-spin" style={{ margin: '0 auto', display: 'block' }} />}
            {/* Invisible element for auto-scroll */}
            <div ref={chatEndRef} />
          </div>
          <form onSubmit={handleChat} style={{ display: 'flex', gap: '0.75rem' }}>
            <input
              type="text"
              placeholder={result ? "Tanya sesuatu tentang materi..." : "Upload materi dulu ya..."}
              value={chatQuery}
              onChange={(e) => setChatQuery(e.target.value)}
              disabled={!result || chatLoading}
            />
            <button type="submit" className="btn" disabled={!result || chatLoading}>
              <Send size={18} />
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}

export default App;

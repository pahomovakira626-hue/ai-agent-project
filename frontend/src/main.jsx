import React from 'react'
import ReactDOM from 'react-dom/client'
import { useState, useEffect } from 'react'

function App() {
    const [status, setStatus] = useState('loading')
    const [message, setMessage] = useState('')
    
    useEffect(() => {
        fetch('http://localhost:8000/')
            .then(res => res.json())
            .then(data => {
                setStatus('online')
                setMessage(data.message)
            })
            .catch(() => setStatus('offline'))
    }, [])
    
    return (
        <div style={{
            minHeight: '100vh',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            fontFamily: 'Arial, sans-serif'
        }}>
            <div style={{
                background: 'white',
                borderRadius: '20px',
                padding: '40px',
                boxShadow: '0 20px 60px rgba(0,0,0,0.3)',
                textAlign: 'center',
                maxWidth: '500px'
            }}>
                <h1 style={{ fontSize: '48px', marginBottom: '10px' }}>🎯</h1>
                <h1 style={{ color: '#333', marginBottom: '20px' }}>AI Agent</h1>
                <h2 style={{ color: '#667eea', marginBottom: '20px' }}>Центр помощи детям с РАС/ОВЗ</h2>
                
                <div style={{
                    padding: '15px',
                    borderRadius: '10px',
                    backgroundColor: status === 'online' ? '#d4edda' : status === 'offline' ? '#f8d7da' : '#fff3cd',
                    color: status === 'online' ? '#155724' : status === 'offline' ? '#721c24' : '#856404',
                    marginBottom: '20px'
                }}>
                    {status === 'online' && '✅ Бэкенд работает'}
                    {status === 'offline' && '❌ Бэкенд не запущен'}
                    {status === 'loading' && '⏳ Проверка подключения...'}
                </div>
                
                {message && <p style={{ color: '#666' }}>{message}</p>}
                
                <div style={{ marginTop: '30px' }}>
                    <a href="http://localhost:8000/docs" 
                       style={{
                           display: 'inline-block',
                           padding: '10px 20px',
                           backgroundColor: '#667eea',
                           color: 'white',
                           textDecoration: 'none',
                           borderRadius: '5px',
                           marginRight: '10px'
                       }}>
                        📚 API Документация
                    </a>
                    <a href="http://localhost:8000/health"
                       style={{
                           display: 'inline-block',
                           padding: '10px 20px',
                           backgroundColor: '#28a745',
                           color: 'white',
                           textDecoration: 'none',
                           borderRadius: '5px'
                       }}>
                        💚 Health Check
                    </a>
                </div>
                
                <div style={{ marginTop: '30px', fontSize: '12px', color: '#999' }}>
                    <p>Backend: http://localhost:8000</p>
                    <p>Frontend: http://localhost:3000</p>
                </div>
            </div>
        </div>
    )
}

ReactDOM.createRoot(document.getElementById('root')).render(<App />)

import { useState, useEffect } from 'react'
import './App.css'

function App() {
  const [message, setMessage] = useState<string>('Завантаження...')

  useEffect(() => {
    // Робимо запит до нашого Django бекенду
    fetch('http://127.0.0.1:8000/api/hello/')
      .then((res) => res.json())
      .then((data) => {
        setMessage(data.message)
      })
      .catch((err) => {
        console.error('Помилка підключення до бекенду:', err)
        setMessage('Не вдалося підключитися до сервера')
      })
  }, [])

  return (
    <div style={{ textAlign: 'center', marginTop: '50px' }}>
      <h1>Fullstack проєкт: Django + React</h1>
      <p style={{ fontSize: '1.2rem', color: '#4CAF50' }}>
        Відповідь від сервера: <strong>{message}</strong>
      </p>
    </div>
  )
}

export default App;
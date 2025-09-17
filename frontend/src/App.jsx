import { useState } from 'react'
import MatrixRain from './components/MatrixRain'
import Dashboard from './components/Dashboard'
import './App.css'

function App() {
  return (
    <div className="relative min-h-screen bg-background text-foreground">
      <MatrixRain />
      <Dashboard />
    </div>
  )
}

export default App


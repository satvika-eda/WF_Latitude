import { Routes, Route } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import BankerBrief from './pages/BankerBrief'
import TransactionTimeline from './pages/TransactionTimeline'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Dashboard />} />
      <Route path="/brief/:frictionEventId" element={<BankerBrief />} />
      <Route path="/customer/:customerId/transactions" element={<TransactionTimeline />} />
    </Routes>
  )
}

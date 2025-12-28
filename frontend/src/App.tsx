import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { Layout } from './components/Layout'
import { Home } from './pages/Home'
import { Login } from './pages/Login'
import { Register } from './pages/Register'
import { Dashboard } from './pages/Dashboard'
import { Learning } from './pages/Learning'
import { Screener } from './pages/Screener'
import { StockDetail } from './pages/StockDetail'
import { Trading } from './pages/Trading'
import { Thesis } from './pages/Thesis'
import { Watchlist } from './pages/Watchlist'
import { Alerts } from './pages/Alerts'
import { Analytics } from './pages/Analytics'
import { Earnings } from './pages/Earnings'

function App() {
    return (
        <BrowserRouter>
            <Routes>
                <Route path="/" element={<Layout />}>
                    {/* Public */}
                    <Route index element={<Home />} />
                    <Route path="login" element={<Login />} />
                    <Route path="register" element={<Register />} />

                    {/* Main Features */}
                    <Route path="dashboard" element={<Dashboard />} />
                    <Route path="learning" element={<Learning />} />
                    <Route path="screener" element={<Screener />} />
                    <Route path="stock/:symbol" element={<StockDetail />} />
                    <Route path="trading" element={<Trading />} />
                    <Route path="thesis" element={<Thesis />} />

                    {/* New Features */}
                    <Route path="watchlist" element={<Watchlist />} />
                    <Route path="alerts" element={<Alerts />} />
                    <Route path="analytics" element={<Analytics />} />
                    <Route path="earnings" element={<Earnings />} />
                </Route>
            </Routes>
        </BrowserRouter>
    )
}

export default App

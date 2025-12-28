import { Outlet, Link, useLocation } from 'react-router-dom'
import {
    Home,
    GraduationCap,
    Search,
    TrendingUp,
    FileText,
    User,
    Menu,
    X
} from 'lucide-react'
import { useState } from 'react'
import { useAuthStore } from '../stores/authStore'

const navItems = [
    { path: '/', label: 'Home', icon: Home },
    { path: '/learning', label: 'Learn', icon: GraduationCap },
    { path: '/screener', label: 'Screener', icon: Search },
    { path: '/earnings', label: 'Earnings', icon: TrendingUp },
    { path: '/trading', label: 'Trading', icon: TrendingUp },
    { path: '/thesis', label: 'Thesis', icon: FileText },
]

export function Layout() {
    const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
    const location = useLocation()
    const { user, isAuthenticated } = useAuthStore()

    return (
        <div className="min-h-screen gradient-bg">
            {/* Navigation */}
            <nav className="glass sticky top-0 z-50 border-b border-dark-700/50">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex items-center justify-between h-16">
                        {/* Logo */}
                        <Link to="/" className="flex items-center space-x-2">
                            <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-accent-500 rounded-xl flex items-center justify-center">
                                <TrendingUp className="w-6 h-6 text-white" />
                            </div>
                            <span className="text-xl font-bold text-white hidden sm:block">
                                Stock<span className="text-primary-400">less</span>
                            </span>
                        </Link>

                        {/* Desktop Navigation */}
                        <div className="hidden md:flex items-center space-x-1">
                            {navItems.map((item) => {
                                const Icon = item.icon
                                const isActive = location.pathname === item.path
                                return (
                                    <Link
                                        key={item.path}
                                        to={item.path}
                                        className={`flex items-center space-x-2 px-4 py-2 rounded-xl transition-all duration-300 ${isActive
                                            ? 'bg-primary-500/20 text-primary-400'
                                            : 'text-dark-300 hover:text-white hover:bg-dark-800'
                                            }`}
                                    >
                                        <Icon className="w-5 h-5" />
                                        <span className="font-medium">{item.label}</span>
                                    </Link>
                                )
                            })}
                        </div>

                        {/* Auth Buttons */}
                        <div className="hidden md:flex items-center space-x-4">
                            {isAuthenticated ? (
                                <Link to="/dashboard" className="flex items-center space-x-2 text-dark-300 hover:text-white">
                                    <User className="w-5 h-5" />
                                    <span>{user?.full_name || 'Dashboard'}</span>
                                </Link>
                            ) : (
                                <>
                                    <Link to="/login" className="text-dark-300 hover:text-white font-medium">
                                        Log in
                                    </Link>
                                    <Link to="/register" className="btn-primary">
                                        Get Started
                                    </Link>
                                </>
                            )}
                        </div>

                        {/* Mobile menu button */}
                        <button
                            className="md:hidden text-dark-300 hover:text-white"
                            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                        >
                            {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
                        </button>
                    </div>
                </div>

                {/* Mobile Navigation */}
                {mobileMenuOpen && (
                    <div className="md:hidden glass border-t border-dark-700/50">
                        <div className="px-4 py-4 space-y-2">
                            {navItems.map((item) => {
                                const Icon = item.icon
                                const isActive = location.pathname === item.path
                                return (
                                    <Link
                                        key={item.path}
                                        to={item.path}
                                        onClick={() => setMobileMenuOpen(false)}
                                        className={`flex items-center space-x-3 px-4 py-3 rounded-xl ${isActive
                                            ? 'bg-primary-500/20 text-primary-400'
                                            : 'text-dark-300 hover:bg-dark-800'
                                            }`}
                                    >
                                        <Icon className="w-5 h-5" />
                                        <span className="font-medium">{item.label}</span>
                                    </Link>
                                )
                            })}
                            <div className="pt-4 border-t border-dark-700 space-y-2">
                                {isAuthenticated ? (
                                    <Link
                                        to="/dashboard"
                                        onClick={() => setMobileMenuOpen(false)}
                                        className="flex items-center space-x-3 px-4 py-3 text-dark-300"
                                    >
                                        <User className="w-5 h-5" />
                                        <span>Dashboard</span>
                                    </Link>
                                ) : (
                                    <>
                                        <Link
                                            to="/login"
                                            onClick={() => setMobileMenuOpen(false)}
                                            className="block px-4 py-3 text-dark-300"
                                        >
                                            Log in
                                        </Link>
                                        <Link
                                            to="/register"
                                            onClick={() => setMobileMenuOpen(false)}
                                            className="block btn-primary text-center"
                                        >
                                            Get Started
                                        </Link>
                                    </>
                                )}
                            </div>
                        </div>
                    </div>
                )}
            </nav>

            {/* Main Content */}
            <main className="min-h-[calc(100vh-64px)]">
                <Outlet />
            </main>

            {/* Footer */}
            <footer className="glass border-t border-dark-700/50 mt-auto">
                <div className="max-w-7xl mx-auto px-4 py-8">
                    <div className="flex flex-col md:flex-row justify-between items-center">
                        <p className="text-dark-400 text-sm">
                            © 2026 Stockless. For educational purposes only.
                        </p>
                        <div className="flex space-x-6 mt-4 md:mt-0">
                            <a href="#" className="text-dark-400 hover:text-white text-sm">Privacy</a>
                            <a href="#" className="text-dark-400 hover:text-white text-sm">Terms</a>
                            <a href="#" className="text-dark-400 hover:text-white text-sm">Support</a>
                        </div>
                    </div>
                </div>
            </footer>
        </div>
    )
}

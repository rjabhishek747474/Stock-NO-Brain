import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import {
    TrendingUp,
    TrendingDown,
    DollarSign,
    BookOpen,
    Target,
    ArrowRight
} from 'lucide-react'
import { tradingApi, learningApi } from '../services/api'
import { useAuthStore } from '../stores/authStore'

export function Dashboard() {
    const user = useAuthStore((state) => state.user)

    const { data: pnl } = useQuery({
        queryKey: ['pnl'],
        queryFn: () => tradingApi.getPnL().then((res) => res.data),
    })

    const { data: progress } = useQuery({
        queryKey: ['progress'],
        queryFn: () => learningApi.getProgress().then((res) => res.data),
    })

    const stats = [
        {
            label: 'Portfolio Value',
            value: pnl?.total_value ? `$${pnl.total_value.toLocaleString()}` : '$100,000',
            change: pnl?.total_pnl_percent || 0,
            icon: DollarSign,
        },
        {
            label: 'Total P&L',
            value: pnl?.total_pnl ? `$${pnl.total_pnl.toLocaleString()}` : '$0',
            change: pnl?.total_pnl_percent || 0,
            icon: pnl?.total_pnl >= 0 ? TrendingUp : TrendingDown,
        },
        {
            label: 'Courses Completed',
            value: `${progress?.completed_lessons || 0}/${progress?.total_lessons || 0}`,
            progress: progress?.completion_percentage || 0,
            icon: BookOpen,
        },
    ]

    return (
        <div className="max-w-7xl mx-auto px-4 py-8 animate-fade-in">
            {/* Welcome Header */}
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-white mb-2">
                    Welcome back, {user?.full_name || 'Investor'}!
                </h1>
                <p className="text-dark-400">Here's your investing dashboard</p>
            </div>

            {/* Stats Grid */}
            <div className="grid md:grid-cols-3 gap-6 mb-8">
                {stats.map((stat, index) => {
                    const Icon = stat.icon
                    const isPositive = stat.change >= 0
                    return (
                        <div key={index} className="glass-card">
                            <div className="flex items-center justify-between mb-4">
                                <span className="text-dark-400">{stat.label}</span>
                                <Icon className={`w-5 h-5 ${isPositive ? 'text-green-400' : 'text-red-400'}`} />
                            </div>
                            <div className="text-2xl font-bold text-white mb-2">{stat.value}</div>
                            {stat.change !== undefined && (
                                <div className={`text-sm ${isPositive ? 'text-green-400' : 'text-red-400'}`}>
                                    {isPositive ? '+' : ''}{stat.change}%
                                </div>
                            )}
                            {stat.progress !== undefined && (
                                <div className="mt-2">
                                    <div className="h-2 bg-dark-700 rounded-full overflow-hidden">
                                        <div
                                            className="h-full bg-primary-500 rounded-full transition-all duration-500"
                                            style={{ width: `${stat.progress}%` }}
                                        />
                                    </div>
                                </div>
                            )}
                        </div>
                    )
                })}
            </div>

            {/* Quick Actions */}
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                <Link to="/learning" className="glass-card card-hover group">
                    <BookOpen className="w-10 h-10 text-blue-400 mb-4" />
                    <h3 className="text-lg font-semibold text-white mb-1">Continue Learning</h3>
                    <p className="text-dark-400 text-sm mb-4">Resume your courses</p>
                    <div className="flex items-center text-primary-400 group-hover:translate-x-1 transition-transform">
                        <span className="text-sm font-medium">Continue</span>
                        <ArrowRight className="w-4 h-4 ml-1" />
                    </div>
                </Link>

                <Link to="/screener" className="glass-card card-hover group">
                    <Target className="w-10 h-10 text-purple-400 mb-4" />
                    <h3 className="text-lg font-semibold text-white mb-1">Find Stocks</h3>
                    <p className="text-dark-400 text-sm mb-4">Screen for opportunities</p>
                    <div className="flex items-center text-primary-400 group-hover:translate-x-1 transition-transform">
                        <span className="text-sm font-medium">Explore</span>
                        <ArrowRight className="w-4 h-4 ml-1" />
                    </div>
                </Link>

                <Link to="/trading" className="glass-card card-hover group">
                    <TrendingUp className="w-10 h-10 text-green-400 mb-4" />
                    <h3 className="text-lg font-semibold text-white mb-1">Paper Trade</h3>
                    <p className="text-dark-400 text-sm mb-4">Practice trading</p>
                    <div className="flex items-center text-primary-400 group-hover:translate-x-1 transition-transform">
                        <span className="text-sm font-medium">Trade</span>
                        <ArrowRight className="w-4 h-4 ml-1" />
                    </div>
                </Link>

                <Link to="/thesis" className="glass-card card-hover group">
                    <DollarSign className="w-10 h-10 text-orange-400 mb-4" />
                    <h3 className="text-lg font-semibold text-white mb-1">Investment Thesis</h3>
                    <p className="text-dark-400 text-sm mb-4">Build your case</p>
                    <div className="flex items-center text-primary-400 group-hover:translate-x-1 transition-transform">
                        <span className="text-sm font-medium">Create</span>
                        <ArrowRight className="w-4 h-4 ml-1" />
                    </div>
                </Link>
            </div>

            {/* Recent Activity Placeholder */}
            <div className="glass-card">
                <h2 className="text-xl font-semibold text-white mb-4">Recent Activity</h2>
                <div className="text-center py-12 text-dark-400">
                    <p>No recent activity. Start exploring to see your activity here!</p>
                </div>
            </div>
        </div>
    )
}

import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Calendar, TrendingUp, TrendingDown, Clock, CheckCircle } from 'lucide-react'
import { api } from '../services/api'

const earningsApi = {
    getCalendar: () => api.get('/market/earnings/calendar').then(r => r.data),
    getUpcoming: () => api.get('/market/earnings/upcoming').then(r => r.data),
    getRecent: () => api.get('/market/earnings/recent').then(r => r.data),
}

export function Earnings() {
    const { data: calendar } = useQuery({
        queryKey: ['earnings', 'calendar'],
        queryFn: earningsApi.getCalendar,
    })

    const { data: upcoming } = useQuery({
        queryKey: ['earnings', 'upcoming'],
        queryFn: earningsApi.getUpcoming,
    })

    const { data: recent } = useQuery({
        queryKey: ['earnings', 'recent'],
        queryFn: earningsApi.getRecent,
    })

    const today = new Date().toISOString().split('T')[0]

    return (
        <div className="max-w-7xl mx-auto px-4 py-8 animate-fade-in">
            {/* Header */}
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-white mb-2">Earnings Calendar</h1>
                <p className="text-dark-400">Track upcoming and recent earnings reports</p>
            </div>

            <div className="grid lg:grid-cols-3 gap-6">
                {/* Upcoming Earnings */}
                <div className="glass-card">
                    <div className="flex items-center space-x-2 mb-4">
                        <Clock className="w-5 h-5 text-yellow-400" />
                        <h2 className="text-lg font-semibold text-white">Upcoming</h2>
                    </div>

                    {upcoming?.upcoming?.length ? (
                        <div className="space-y-3">
                            {upcoming.upcoming.map((event: Record<string, unknown>) => (
                                <Link
                                    key={`${event.symbol}-${event.earnings_date}`}
                                    to={`/stock/${event.symbol}`}
                                    className="flex items-center justify-between p-3 bg-dark-800 rounded-xl hover:bg-dark-700 transition-colors"
                                >
                                    <div>
                                        <p className="font-semibold text-white">{event.symbol as string}</p>
                                        <p className="text-xs text-dark-400">
                                            {event.earnings_date as string} {event.time as string}
                                        </p>
                                    </div>
                                    <div className="text-right">
                                        <p className="text-dark-300 text-sm">EPS Est.</p>
                                        <p className="text-white font-medium">${(event.eps_estimate as number)?.toFixed(2)}</p>
                                    </div>
                                </Link>
                            ))}
                        </div>
                    ) : (
                        <p className="text-dark-400 text-center py-4">No upcoming earnings</p>
                    )}
                </div>

                {/* Recent Results */}
                <div className="glass-card">
                    <div className="flex items-center space-x-2 mb-4">
                        <CheckCircle className="w-5 h-5 text-green-400" />
                        <h2 className="text-lg font-semibold text-white">Recent Results</h2>
                    </div>

                    {recent?.recent?.length ? (
                        <div className="space-y-3">
                            {recent.recent.map((event: Record<string, unknown>) => {
                                const surprise = event.surprise_percent as number
                                return (
                                    <Link
                                        key={`${event.symbol}-${event.earnings_date}`}
                                        to={`/stock/${event.symbol}`}
                                        className="flex items-center justify-between p-3 bg-dark-800 rounded-xl hover:bg-dark-700 transition-colors"
                                    >
                                        <div className="flex items-center space-x-3">
                                            {surprise >= 0 ? (
                                                <TrendingUp className="w-5 h-5 text-green-400" />
                                            ) : (
                                                <TrendingDown className="w-5 h-5 text-red-400" />
                                            )}
                                            <div>
                                                <p className="font-semibold text-white">{event.symbol as string}</p>
                                                <p className="text-xs text-dark-400">{event.earnings_date as string}</p>
                                            </div>
                                        </div>
                                        <div className="text-right">
                                            <p className={`font-medium ${surprise >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                                                {surprise >= 0 ? '+' : ''}{surprise?.toFixed(2)}%
                                            </p>
                                            <p className="text-xs text-dark-400">
                                                ${(event.eps_actual as number)?.toFixed(2)} vs ${(event.eps_estimate as number)?.toFixed(2)}
                                            </p>
                                        </div>
                                    </Link>
                                )
                            })}
                        </div>
                    ) : (
                        <p className="text-dark-400 text-center py-4">No recent results</p>
                    )}
                </div>

                {/* Calendar View */}
                <div className="glass-card">
                    <div className="flex items-center space-x-2 mb-4">
                        <Calendar className="w-5 h-5 text-purple-400" />
                        <h2 className="text-lg font-semibold text-white">This Week</h2>
                    </div>

                    {calendar?.by_date ? (
                        <div className="space-y-4">
                            {Object.entries(calendar.by_date).slice(0, 5).map(([date, events]) => (
                                <div key={date}>
                                    <p className={`text-sm font-medium mb-2 ${date === today ? 'text-primary-400' : 'text-dark-400'
                                        }`}>
                                        {date === today ? 'Today' : new Date(date).toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}
                                    </p>
                                    <div className="flex flex-wrap gap-2">
                                        {(events as Array<Record<string, unknown>>).map((e) => (
                                            <Link
                                                key={e.symbol as string}
                                                to={`/stock/${e.symbol}`}
                                                className="px-3 py-1 bg-dark-800 rounded-lg text-sm font-medium text-white hover:bg-dark-700"
                                            >
                                                {e.symbol as string}
                                            </Link>
                                        ))}
                                    </div>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <p className="text-dark-400 text-center py-4">No calendar data</p>
                    )}
                </div>
            </div>
        </div>
    )
}

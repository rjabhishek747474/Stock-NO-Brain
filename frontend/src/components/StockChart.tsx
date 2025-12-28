import { useState, useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
    AreaChart,
    Area,
    XAxis,
    YAxis,
    Tooltip,
    ResponsiveContainer,
    ReferenceLine,
} from 'recharts'
import { marketApi } from '../services/api'

interface StockChartProps {
    symbol: string
    isIndian?: boolean
}

const PERIODS = [
    { key: '1d', label: '1D', interval: '5m' },
    { key: '5d', label: '5D', interval: '15m' },
    { key: '1mo', label: '1M', interval: '1d' },
    { key: '6mo', label: '6M', interval: '1d' },
    { key: 'ytd', label: 'YTD', interval: '1d' },
    { key: '1y', label: '1Y', interval: '1d' },
    { key: '5y', label: '5Y', interval: '1wk' },
    { key: 'max', label: 'Max', interval: '1mo' },
]

export function StockChart({ symbol, isIndian = false }: StockChartProps) {
    const [selectedPeriod, setSelectedPeriod] = useState('1y')
    const currencySymbol = isIndian ? '₹' : '$'

    const { data: priceData, isLoading } = useQuery({
        queryKey: ['prices', symbol, selectedPeriod],
        queryFn: () => marketApi.getPrices(symbol, selectedPeriod).then((res) => res.data),
        enabled: !!symbol,
        staleTime: 60000, // 1 minute
    })

    const { data: quote } = useQuery({
        queryKey: ['quote', symbol],
        queryFn: () => marketApi.getQuote(symbol).then((res) => res.data),
        enabled: !!symbol,
        refetchInterval: 30000, // Refresh every 30s
    })

    // Process chart data
    const chartData = useMemo(() => {
        if (!priceData?.prices?.length) return []

        return priceData.prices.map((p: { date: string; close: number; open: number; high: number; low: number; volume: number }) => ({
            date: p.date,
            price: p.close,
            open: p.open,
            high: p.high,
            low: p.low,
            volume: p.volume,
            // Format date for display
            displayDate: formatDate(p.date, selectedPeriod),
        }))
    }, [priceData, selectedPeriod])

    // Calculate price change
    const priceChange = useMemo(() => {
        if (!chartData.length) return { value: 0, percent: 0, isPositive: true }

        const startPrice = chartData[0].price
        const endPrice = chartData[chartData.length - 1].price
        const change = endPrice - startPrice
        const percent = (change / startPrice) * 100

        return {
            value: change,
            percent,
            isPositive: change >= 0,
        }
    }, [chartData])

    // Previous close for reference line
    const previousClose = quote?.previous_close || (chartData[0]?.price ?? 0)

    if (isLoading) {
        return (
            <div className="h-80 flex items-center justify-center bg-dark-800/30 rounded-xl">
                <div className="text-dark-400">Loading chart...</div>
            </div>
        )
    }

    if (!chartData.length) {
        return (
            <div className="h-80 flex items-center justify-center bg-dark-800/30 rounded-xl">
                <div className="text-dark-400">No price data available</div>
            </div>
        )
    }

    const minPrice = Math.min(...chartData.map((d: { price: number }) => d.price)) * 0.998
    const maxPrice = Math.max(...chartData.map((d: { price: number }) => d.price)) * 1.002

    return (
        <div className="space-y-4">
            {/* Period Tabs */}
            <div className="flex items-center gap-1 border-b border-dark-700 pb-2">
                {PERIODS.map((period) => (
                    <button
                        key={period.key}
                        onClick={() => setSelectedPeriod(period.key)}
                        className={`px-4 py-2 text-sm font-medium rounded-t-lg transition-all ${selectedPeriod === period.key
                                ? 'bg-dark-700 text-primary-400 border-b-2 border-primary-400'
                                : 'text-dark-400 hover:text-white hover:bg-dark-800'
                            }`}
                    >
                        {period.label}
                    </button>
                ))}
            </div>

            {/* Chart */}
            <div className="h-80 bg-dark-800/30 rounded-xl p-4">
                <ResponsiveContainer width="100%" height="100%">
                    <AreaChart
                        data={chartData}
                        margin={{ top: 10, right: 10, left: 0, bottom: 0 }}
                    >
                        <defs>
                            <linearGradient id="priceGradient" x1="0" y1="0" x2="0" y2="1">
                                <stop
                                    offset="0%"
                                    stopColor={priceChange.isPositive ? '#22c55e' : '#ef4444'}
                                    stopOpacity={0.3}
                                />
                                <stop
                                    offset="100%"
                                    stopColor={priceChange.isPositive ? '#22c55e' : '#ef4444'}
                                    stopOpacity={0}
                                />
                            </linearGradient>
                        </defs>

                        <XAxis
                            dataKey="displayDate"
                            axisLine={false}
                            tickLine={false}
                            tick={{ fill: '#6b7280', fontSize: 11 }}
                            interval="preserveStartEnd"
                            minTickGap={50}
                        />

                        <YAxis
                            domain={[minPrice, maxPrice]}
                            axisLine={false}
                            tickLine={false}
                            tick={{ fill: '#6b7280', fontSize: 11 }}
                            tickFormatter={(value) => `${currencySymbol}${value.toFixed(0)}`}
                            orientation="right"
                            width={70}
                        />

                        <Tooltip
                            content={({ active, payload }) => {
                                if (active && payload && payload.length) {
                                    const data = payload[0].payload
                                    return (
                                        <div className="bg-dark-900 border border-dark-700 rounded-lg p-3 shadow-xl">
                                            <p className="text-dark-400 text-xs mb-1">{data.date}</p>
                                            <p className="text-white font-semibold text-lg">
                                                {currencySymbol}{data.price.toFixed(2)}
                                            </p>
                                            <div className="grid grid-cols-2 gap-x-4 gap-y-1 mt-2 text-xs">
                                                <span className="text-dark-400">Open:</span>
                                                <span className="text-white">{currencySymbol}{data.open?.toFixed(2)}</span>
                                                <span className="text-dark-400">High:</span>
                                                <span className="text-white">{currencySymbol}{data.high?.toFixed(2)}</span>
                                                <span className="text-dark-400">Low:</span>
                                                <span className="text-white">{currencySymbol}{data.low?.toFixed(2)}</span>
                                            </div>
                                        </div>
                                    )
                                }
                                return null
                            }}
                        />

                        {/* Previous close reference line */}
                        {selectedPeriod === '1d' && previousClose && (
                            <ReferenceLine
                                y={previousClose}
                                stroke="#6b7280"
                                strokeDasharray="3 3"
                                label={{
                                    value: `Prev: ${currencySymbol}${previousClose.toFixed(2)}`,
                                    position: 'left',
                                    fill: '#6b7280',
                                    fontSize: 10,
                                }}
                            />
                        )}

                        <Area
                            type="monotone"
                            dataKey="price"
                            stroke={priceChange.isPositive ? '#22c55e' : '#ef4444'}
                            strokeWidth={2}
                            fill="url(#priceGradient)"
                            dot={false}
                            activeDot={{
                                r: 4,
                                fill: priceChange.isPositive ? '#22c55e' : '#ef4444',
                                stroke: '#fff',
                                strokeWidth: 2,
                            }}
                        />
                    </AreaChart>
                </ResponsiveContainer>
            </div>

            {/* Chart Footer */}
            <div className="flex items-center justify-between text-sm">
                <div className="flex items-center gap-4">
                    <span className="text-dark-400">
                        {chartData.length} data points
                    </span>
                    <span className={priceChange.isPositive ? 'text-green-400' : 'text-red-400'}>
                        {priceChange.isPositive ? '+' : ''}{currencySymbol}{priceChange.value.toFixed(2)}
                        ({priceChange.isPositive ? '+' : ''}{priceChange.percent.toFixed(2)}%)
                    </span>
                </div>
                <span className="text-dark-500 text-xs">
                    {selectedPeriod.toUpperCase()} • Data from Yahoo Finance
                </span>
            </div>
        </div>
    )
}

// Helper to format dates based on period
function formatDate(dateStr: string, period: string): string {
    const date = new Date(dateStr)

    if (period === '1d' || period === '5d') {
        return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })
    } else if (period === '1mo' || period === '6mo' || period === 'ytd') {
        return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
    } else {
        return date.toLocaleDateString('en-US', { month: 'short', year: '2-digit' })
    }
}

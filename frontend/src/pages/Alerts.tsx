import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Bell, Plus, Trash2, CheckCircle, XCircle } from 'lucide-react'
import { api } from '../services/api'

const alertsApi = {
    getAll: () => api.get('/users/alerts').then(r => r.data),
    create: (data: { symbol: string; alert_type: string; target_value: number; note?: string }) =>
        api.post('/users/alerts', data).then(r => r.data),
    cancel: (id: string) => api.delete(`/users/alerts/${id}`).then(r => r.data),
}

const ALERT_TYPES = [
    { value: 'price_above', label: 'Price Above' },
    { value: 'price_below', label: 'Price Below' },
    { value: 'percent_change_up', label: '% Change Up' },
    { value: 'percent_change_down', label: '% Change Down' },
]

export function Alerts() {
    const [creating, setCreating] = useState(false)
    const [symbol, setSymbol] = useState('')
    const [alertType, setAlertType] = useState('price_above')
    const [targetValue, setTargetValue] = useState('')
    const [note, setNote] = useState('')
    const queryClient = useQueryClient()

    const { data, isLoading } = useQuery({
        queryKey: ['alerts'],
        queryFn: alertsApi.getAll,
    })

    const createAlert = useMutation({
        mutationFn: alertsApi.create,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['alerts'] })
            setSymbol('')
            setTargetValue('')
            setNote('')
            setCreating(false)
        },
    })

    const cancelAlert = useMutation({
        mutationFn: alertsApi.cancel,
        onSuccess: () => queryClient.invalidateQueries({ queryKey: ['alerts'] }),
    })

    const handleCreate = (e: React.FormEvent) => {
        e.preventDefault()
        if (symbol && targetValue) {
            createAlert.mutate({
                symbol: symbol.toUpperCase(),
                alert_type: alertType,
                target_value: parseFloat(targetValue),
                note: note || undefined,
            })
        }
    }

    const getStatusIcon = (status: string) => {
        switch (status) {
            case 'triggered':
                return <CheckCircle className="w-5 h-5 text-green-400" />
            case 'cancelled':
                return <XCircle className="w-5 h-5 text-red-400" />
            default:
                return <Bell className="w-5 h-5 text-yellow-400" />
        }
    }

    return (
        <div className="max-w-4xl mx-auto px-4 py-8 animate-fade-in">
            {/* Header */}
            <div className="flex items-center justify-between mb-8">
                <div>
                    <h1 className="text-3xl font-bold text-white mb-2">Price Alerts</h1>
                    <p className="text-dark-400">Get notified when prices hit your targets</p>
                </div>
                <button
                    onClick={() => setCreating(!creating)}
                    className="btn-primary flex items-center space-x-2"
                >
                    <Plus className="w-5 h-5" />
                    <span>New Alert</span>
                </button>
            </div>

            {/* Create Form */}
            {creating && (
                <div className="glass-card mb-6">
                    <h2 className="text-lg font-semibold text-white mb-4">Create Price Alert</h2>
                    <form onSubmit={handleCreate} className="space-y-4">
                        <div className="grid md:grid-cols-3 gap-4">
                            <div>
                                <label className="block text-dark-300 text-sm mb-2">Symbol</label>
                                <input
                                    type="text"
                                    value={symbol}
                                    onChange={(e) => setSymbol(e.target.value.toUpperCase())}
                                    placeholder="AAPL"
                                    className="input-field"
                                    required
                                />
                            </div>
                            <div>
                                <label className="block text-dark-300 text-sm mb-2">Alert Type</label>
                                <select
                                    value={alertType}
                                    onChange={(e) => setAlertType(e.target.value)}
                                    className="input-field"
                                >
                                    {ALERT_TYPES.map(t => (
                                        <option key={t.value} value={t.value}>{t.label}</option>
                                    ))}
                                </select>
                            </div>
                            <div>
                                <label className="block text-dark-300 text-sm mb-2">Target Value</label>
                                <input
                                    type="number"
                                    value={targetValue}
                                    onChange={(e) => setTargetValue(e.target.value)}
                                    placeholder="150.00"
                                    className="input-field"
                                    step="0.01"
                                    required
                                />
                            </div>
                        </div>
                        <div>
                            <label className="block text-dark-300 text-sm mb-2">Note (optional)</label>
                            <input
                                type="text"
                                value={note}
                                onChange={(e) => setNote(e.target.value)}
                                placeholder="Reminder note..."
                                className="input-field"
                            />
                        </div>
                        <div className="flex gap-4">
                            <button type="submit" className="btn-primary">Create Alert</button>
                            <button type="button" onClick={() => setCreating(false)} className="btn-secondary">Cancel</button>
                        </div>
                    </form>
                </div>
            )}

            {/* Alerts List */}
            {isLoading ? (
                <div className="space-y-4">
                    {[1, 2, 3].map(i => (
                        <div key={i} className="glass-card animate-pulse h-20" />
                    ))}
                </div>
            ) : data?.alerts?.length ? (
                <div className="space-y-4">
                    {data.alerts.map((alert: Record<string, unknown>) => (
                        <div key={alert.id as string} className="glass-card">
                            <div className="flex items-center justify-between">
                                <div className="flex items-center space-x-4">
                                    {getStatusIcon(alert.status as string)}
                                    <div>
                                        <div className="flex items-center space-x-2">
                                            <span className="font-bold text-white text-lg">{alert.symbol as string}</span>
                                            <span className={`px-2 py-0.5 rounded text-xs ${alert.status === 'active' ? 'bg-yellow-500/20 text-yellow-400' :
                                                alert.status === 'triggered' ? 'bg-green-500/20 text-green-400' :
                                                    'bg-dark-700 text-dark-400'
                                                }`}>
                                                {(alert.status as string)?.toUpperCase()}
                                            </span>
                                        </div>
                                        <p className="text-dark-400">
                                            {(alert.alert_type as string)?.replace('_', ' ')} ${alert.target_value as number}
                                        </p>
                                        {alert.note && (
                                            <p className="text-dark-500 text-sm mt-1">{String(alert.note)}</p>
                                        )}
                                    </div>
                                </div>
                                {alert.status === 'active' && (
                                    <button
                                        onClick={() => cancelAlert.mutate(alert.id as string)}
                                        className="text-dark-500 hover:text-red-400 p-2"
                                    >
                                        <Trash2 className="w-5 h-5" />
                                    </button>
                                )}
                            </div>
                        </div>
                    ))}
                </div>
            ) : (
                <div className="glass-card text-center py-16">
                    <Bell className="w-16 h-16 text-dark-600 mx-auto mb-4" />
                    <h3 className="text-xl font-semibold text-white mb-2">No Alerts Yet</h3>
                    <p className="text-dark-400 mb-6">
                        Create price alerts to get notified when stocks hit your targets
                    </p>
                    <button onClick={() => setCreating(true)} className="btn-primary">
                        Create Your First Alert
                    </button>
                </div>
            )}
        </div>
    )
}

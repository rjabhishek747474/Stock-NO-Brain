import { Link } from 'react-router-dom'
import {
    TrendingUp,
    GraduationCap,
    Search,
    BarChart3,
    FileText,
    ArrowRight,
    CheckCircle,
    Zap
} from 'lucide-react'

const features = [
    {
        icon: GraduationCap,
        title: 'Learn Investing',
        description: 'Interactive courses from basics to advanced strategies',
        color: 'from-blue-500 to-cyan-500',
    },
    {
        icon: Search,
        title: 'Stock Screener',
        description: 'Find stocks matching your investment criteria',
        color: 'from-purple-500 to-pink-500',
    },
    {
        icon: BarChart3,
        title: 'Paper Trading',
        description: 'Practice with $100k virtual money risk-free',
        color: 'from-green-500 to-emerald-500',
    },
    {
        icon: FileText,
        title: 'Investment Thesis',
        description: 'Build structured investment cases',
        color: 'from-orange-500 to-red-500',
    },
]

const benefits = [
    'No financial risk - Learn with virtual money',
    'Real market data from Yahoo Finance',
    'Personalized learning path',
    'Track your progress and performance',
    'Build investment theses like a pro',
    'Backtest your strategies',
]

export function Home() {
    return (
        <div className="animate-fade-in">
            {/* Hero Section */}
            <section className="relative overflow-hidden">
                <div className="max-w-7xl mx-auto px-4 py-20 sm:py-32">
                    <div className="text-center">
                        <div className="inline-flex items-center space-x-2 bg-primary-500/10 text-primary-400 px-4 py-2 rounded-full mb-8">
                            <Zap className="w-4 h-4" />
                            <span className="text-sm font-medium">Learn investing the smart way</span>
                        </div>

                        <h1 className="text-4xl sm:text-6xl lg:text-7xl font-bold text-white mb-6 leading-tight">
                            Master Investing
                            <br />
                            <span className="bg-gradient-to-r from-primary-400 via-accent-400 to-primary-400 bg-clip-text text-transparent">
                                Without the Risk
                            </span>
                        </h1>

                        <p className="text-lg sm:text-xl text-dark-300 max-w-2xl mx-auto mb-10">
                            Learn stock market investing through interactive courses, practice with paper trading,
                            and build your investment thesis - all in one platform.
                        </p>

                        <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
                            <Link to="/register" className="btn-primary flex items-center space-x-2 text-lg">
                                <span>Start Learning Free</span>
                                <ArrowRight className="w-5 h-5" />
                            </Link>
                            <Link to="/screener" className="btn-secondary flex items-center space-x-2 text-lg">
                                <Search className="w-5 h-5" />
                                <span>Explore Stocks</span>
                            </Link>
                        </div>
                    </div>
                </div>

                {/* Decorative elements */}
                <div className="absolute top-1/2 left-0 w-72 h-72 bg-primary-500/30 rounded-full blur-[128px] -translate-y-1/2" />
                <div className="absolute top-1/2 right-0 w-72 h-72 bg-accent-500/30 rounded-full blur-[128px] -translate-y-1/2" />
            </section>

            {/* Features Grid */}
            <section className="py-20 relative">
                <div className="max-w-7xl mx-auto px-4">
                    <h2 className="text-3xl sm:text-4xl font-bold text-white text-center mb-4">
                        Everything You Need to Start Investing
                    </h2>
                    <p className="text-dark-400 text-center max-w-2xl mx-auto mb-16">
                        From beginner courses to advanced tools, we've got you covered
                    </p>

                    <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
                        {features.map((feature, index) => {
                            const Icon = feature.icon
                            return (
                                <div
                                    key={index}
                                    className="glass-card card-hover group"
                                >
                                    <div className={`w-14 h-14 rounded-xl bg-gradient-to-br ${feature.color} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                                        <Icon className="w-7 h-7 text-white" />
                                    </div>
                                    <h3 className="text-xl font-semibold text-white mb-2">{feature.title}</h3>
                                    <p className="text-dark-400">{feature.description}</p>
                                </div>
                            )
                        })}
                    </div>
                </div>
            </section>

            {/* Benefits Section */}
            <section className="py-20 glass">
                <div className="max-w-7xl mx-auto px-4">
                    <div className="grid lg:grid-cols-2 gap-12 items-center">
                        <div>
                            <h2 className="text-3xl sm:text-4xl font-bold text-white mb-6">
                                Why Choose Stockless?
                            </h2>
                            <p className="text-dark-300 text-lg mb-8">
                                We make stock market investing accessible to everyone through education,
                                practice, and powerful tools.
                            </p>

                            <ul className="space-y-4">
                                {benefits.map((benefit, index) => (
                                    <li key={index} className="flex items-center space-x-3">
                                        <CheckCircle className="w-5 h-5 text-primary-400 flex-shrink-0" />
                                        <span className="text-dark-200">{benefit}</span>
                                    </li>
                                ))}
                            </ul>
                        </div>

                        <div className="glass-card bg-gradient-to-br from-primary-500/10 to-accent-500/10">
                            <div className="flex items-center space-x-4 mb-6">
                                <div className="w-12 h-12 bg-primary-500 rounded-xl flex items-center justify-center">
                                    <TrendingUp className="w-6 h-6 text-white" />
                                </div>
                                <div>
                                    <h3 className="text-xl font-semibold text-white">Paper Trading</h3>
                                    <p className="text-dark-400">Practice risk-free</p>
                                </div>
                            </div>

                            <div className="space-y-4">
                                <div className="flex justify-between items-center p-4 bg-dark-800/50 rounded-xl">
                                    <span className="text-dark-300">Starting Balance</span>
                                    <span className="text-white font-semibold">$100,000</span>
                                </div>
                                <div className="flex justify-between items-center p-4 bg-dark-800/50 rounded-xl">
                                    <span className="text-dark-300">Current Value</span>
                                    <span className="text-green-400 font-semibold">$112,450</span>
                                </div>
                                <div className="flex justify-between items-center p-4 bg-dark-800/50 rounded-xl">
                                    <span className="text-dark-300">Total Return</span>
                                    <span className="text-green-400 font-semibold">+12.45%</span>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            {/* CTA Section */}
            <section className="py-20">
                <div className="max-w-4xl mx-auto px-4 text-center">
                    <h2 className="text-3xl sm:text-4xl font-bold text-white mb-6">
                        Ready to Start Your Investing Journey?
                    </h2>
                    <p className="text-dark-300 text-lg mb-8">
                        Join thousands of learners mastering the stock market without risking real money.
                    </p>
                    <Link to="/register" className="btn-primary inline-flex items-center space-x-2 text-lg">
                        <span>Get Started for Free</span>
                        <ArrowRight className="w-5 h-5" />
                    </Link>
                </div>
            </section>
        </div>
    )
}

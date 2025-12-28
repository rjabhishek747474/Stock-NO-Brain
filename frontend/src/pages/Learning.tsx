import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
    BookOpen, Clock, ChevronRight, ExternalLink,
    Play, CheckCircle, Target, LineChart, Calculator,
    ArrowLeft, Award, Lightbulb
} from 'lucide-react'
import { learningApi } from '../services/api'
import ReactMarkdown from 'react-markdown'

// Icon mapping for modules
const iconMap: Record<string, React.ElementType> = {
    BookOpen: BookOpen,
    LineChart: LineChart,
    Calculator: Calculator,
    Target: Target,
}

interface Module {
    id: string
    title: string
    subtitle: string
    description: string
    icon: string
    color: string
    source: string
    source_url: string
    chapters_count: number
    lessons_count: number
    total_duration: number
}

interface Lesson {
    id: string
    title: string
    content: string
    quiz?: Array<{
        question: string
        options: string[]
        correct: number
        explanation: string
    }>
}

interface Chapter {
    id: string
    title: string
    duration: number
    lessons: Array<{ id: string; title: string; has_quiz: boolean }>
}

interface ModuleDetail {
    id: string
    title: string
    subtitle: string
    description: string
    color: string
    source: string
    source_url: string
    chapters: Chapter[]
    external_resources: Array<{ title: string; url: string; type: string }>
}

export function Learning() {
    const [selectedModule, setSelectedModule] = useState<string | null>(null)
    const [selectedLesson, setSelectedLesson] = useState<{
        moduleId: string
        chapterId: string
        lessonId: string
    } | null>(null)
    const [quizAnswers, setQuizAnswers] = useState<Record<string, number>>({})
    const [showQuizResults, setShowQuizResults] = useState<Record<string, boolean>>({})

    // Fetch all modules
    const { data: modulesData, isLoading: modulesLoading } = useQuery({
        queryKey: ['learning-modules'],
        queryFn: () => learningApi.getModules().then((res) => res.data),
    })

    // Fetch module detail when selected
    const { data: moduleDetail, isLoading: moduleLoading } = useQuery({
        queryKey: ['learning-module', selectedModule],
        queryFn: () => learningApi.getModule(selectedModule!).then((res) => res.data),
        enabled: !!selectedModule && !selectedLesson,
    })

    // Fetch lesson content when selected
    const { data: lessonData, isLoading: lessonLoading } = useQuery({
        queryKey: ['learning-lesson', selectedLesson],
        queryFn: () =>
            learningApi.getLesson(
                selectedLesson!.moduleId,
                selectedLesson!.chapterId,
                selectedLesson!.lessonId
            ).then((res) => res.data),
        enabled: !!selectedLesson,
    })

    // Fetch external resources
    const { data: resources } = useQuery({
        queryKey: ['learning-resources'],
        queryFn: () => learningApi.getResources().then((res) => res.data),
    })

    const modules: Module[] = modulesData?.modules || []
    const detail: ModuleDetail | undefined = moduleDetail
    const lesson: Lesson | undefined = lessonData?.lesson

    // Handle quiz answer
    const handleQuizAnswer = (questionIndex: number, answerIndex: number) => {
        setQuizAnswers(prev => ({
            ...prev,
            [`${selectedLesson?.lessonId}-${questionIndex}`]: answerIndex
        }))
        setShowQuizResults(prev => ({
            ...prev,
            [`${selectedLesson?.lessonId}-${questionIndex}`]: true
        }))
    }

    // Render lesson content with quiz
    if (selectedLesson && lesson) {
        return (
            <div className="max-w-4xl mx-auto px-4 py-8 animate-fade-in">
                {/* Back Button */}
                <button
                    onClick={() => setSelectedLesson(null)}
                    className="flex items-center space-x-2 text-dark-400 hover:text-white mb-6 transition-colors"
                >
                    <ArrowLeft className="w-5 h-5" />
                    <span>Back to {lessonData?.chapter_title}</span>
                </button>

                {/* Lesson Header */}
                <div className="glass-card mb-6">
                    <p className="text-primary-400 text-sm mb-2">{lessonData?.module_title} • {lessonData?.chapter_title}</p>
                    <h1 className="text-2xl font-bold text-white">{lesson.title}</h1>
                </div>

                {/* Lesson Content */}
                <div className="glass-card prose prose-invert max-w-none">
                    <ReactMarkdown
                        components={{
                            h2: ({ children }) => <h2 className="text-xl font-bold text-white mt-6 mb-4">{children}</h2>,
                            h3: ({ children }) => <h3 className="text-lg font-semibold text-primary-400 mt-4 mb-2">{children}</h3>,
                            p: ({ children }) => <p className="text-dark-300 mb-4 leading-relaxed">{children}</p>,
                            ul: ({ children }) => <ul className="list-disc list-inside text-dark-300 mb-4 space-y-2">{children}</ul>,
                            ol: ({ children }) => <ol className="list-decimal list-inside text-dark-300 mb-4 space-y-2">{children}</ol>,
                            li: ({ children }) => <li className="text-dark-300">{children}</li>,
                            strong: ({ children }) => <strong className="text-white font-semibold">{children}</strong>,
                            code: ({ children }) => <code className="bg-dark-700 px-2 py-1 rounded text-primary-400 text-sm">{children}</code>,
                            pre: ({ children }) => <pre className="bg-dark-800 p-4 rounded-xl overflow-x-auto mb-4">{children}</pre>,
                            blockquote: ({ children }) => (
                                <blockquote className="border-l-4 border-primary-500 pl-4 my-4 bg-dark-800/50 py-2 rounded-r-lg">
                                    {children}
                                </blockquote>
                            ),
                            table: ({ children }) => (
                                <div className="overflow-x-auto mb-4">
                                    <table className="w-full border-collapse">{children}</table>
                                </div>
                            ),
                            th: ({ children }) => <th className="bg-dark-700 px-4 py-2 text-left text-white font-semibold border border-dark-600">{children}</th>,
                            td: ({ children }) => <td className="px-4 py-2 text-dark-300 border border-dark-700">{children}</td>,
                            a: ({ href, children }) => (
                                <a href={href} target="_blank" rel="noopener noreferrer" className="text-primary-400 hover:text-primary-300 underline">
                                    {children}
                                </a>
                            ),
                        }}
                    >
                        {lesson.content}
                    </ReactMarkdown>
                </div>

                {/* Quiz Section */}
                {lesson.quiz && lesson.quiz.length > 0 && (
                    <div className="glass-card mt-6">
                        <div className="flex items-center space-x-3 mb-6">
                            <div className="w-10 h-10 rounded-xl bg-accent-500/20 flex items-center justify-center">
                                <Award className="w-5 h-5 text-accent-400" />
                            </div>
                            <div>
                                <h2 className="text-lg font-semibold text-white">Test Your Knowledge</h2>
                                <p className="text-dark-400 text-sm">Answer the quiz to reinforce your learning</p>
                            </div>
                        </div>

                        {lesson.quiz.map((q, qIndex) => {
                            const answerKey = `${lesson.id}-${qIndex}`
                            const selectedAnswer = quizAnswers[answerKey]
                            const showResult = showQuizResults[answerKey]
                            const isCorrect = selectedAnswer === q.correct

                            return (
                                <div key={qIndex} className="mb-6 p-4 bg-dark-800/50 rounded-xl">
                                    <p className="text-white font-medium mb-4">
                                        <span className="text-primary-400 mr-2">Q{qIndex + 1}.</span>
                                        {q.question}
                                    </p>
                                    <div className="grid gap-2">
                                        {q.options.map((option, oIndex) => {
                                            let bgColor = 'bg-dark-700 hover:bg-dark-600'
                                            if (showResult) {
                                                if (oIndex === q.correct) {
                                                    bgColor = 'bg-green-500/20 border-green-500'
                                                } else if (oIndex === selectedAnswer && oIndex !== q.correct) {
                                                    bgColor = 'bg-red-500/20 border-red-500'
                                                }
                                            } else if (selectedAnswer === oIndex) {
                                                bgColor = 'bg-primary-500/20 border-primary-500'
                                            }

                                            return (
                                                <button
                                                    key={oIndex}
                                                    onClick={() => !showResult && handleQuizAnswer(qIndex, oIndex)}
                                                    disabled={showResult}
                                                    className={`w-full text-left p-3 rounded-lg border border-transparent transition-all ${bgColor} ${showResult ? 'cursor-default' : 'cursor-pointer'
                                                        }`}
                                                >
                                                    <span className="text-dark-400 mr-2">{String.fromCharCode(65 + oIndex)}.</span>
                                                    <span className="text-white">{option}</span>
                                                </button>
                                            )
                                        })}
                                    </div>

                                    {showResult && (
                                        <div className={`mt-4 p-3 rounded-lg ${isCorrect ? 'bg-green-500/10' : 'bg-yellow-500/10'}`}>
                                            <div className="flex items-center space-x-2 mb-2">
                                                {isCorrect ? (
                                                    <CheckCircle className="w-5 h-5 text-green-400" />
                                                ) : (
                                                    <Lightbulb className="w-5 h-5 text-yellow-400" />
                                                )}
                                                <span className={`font-medium ${isCorrect ? 'text-green-400' : 'text-yellow-400'}`}>
                                                    {isCorrect ? 'Correct!' : 'Not quite'}
                                                </span>
                                            </div>
                                            <p className="text-dark-300 text-sm">{q.explanation}</p>
                                        </div>
                                    )}
                                </div>
                            )
                        })}
                    </div>
                )}
            </div>
        )
    }

    // Render module detail
    if (selectedModule && detail) {
        return (
            <div className="max-w-5xl mx-auto px-4 py-8 animate-fade-in">
                {/* Back Button */}
                <button
                    onClick={() => setSelectedModule(null)}
                    className="flex items-center space-x-2 text-dark-400 hover:text-white mb-6 transition-colors"
                >
                    <ArrowLeft className="w-5 h-5" />
                    <span>Back to All Modules</span>
                </button>

                {/* Module Header */}
                <div className={`glass-card mb-6 bg-gradient-to-r ${detail.color} bg-opacity-10`}>
                    <h1 className="text-3xl font-bold text-white mb-2">{detail.title}</h1>
                    <p className="text-dark-300 mb-4">{detail.description}</p>
                    <div className="flex items-center gap-4 text-sm">
                        <span className="text-dark-400">
                            Source: <a href={detail.source_url} target="_blank" rel="noopener noreferrer"
                                className="text-primary-400 hover:underline">{detail.source}</a>
                        </span>
                    </div>
                </div>

                {/* Chapters */}
                <h2 className="text-xl font-semibold text-white mb-4">Chapters</h2>
                <div className="space-y-4">
                    {detail.chapters?.map((chapter) => (
                        <div key={chapter.id} className="glass-card">
                            <div className="flex items-center justify-between mb-4">
                                <div>
                                    <h3 className="text-lg font-semibold text-white">{chapter.title}</h3>
                                    <div className="flex items-center gap-2 text-sm text-dark-400">
                                        <Clock className="w-4 h-4" />
                                        <span>{chapter.duration} min</span>
                                        <span>•</span>
                                        <span>{chapter.lessons?.length} lessons</span>
                                    </div>
                                </div>
                            </div>
                            <div className="space-y-2">
                                {chapter.lessons?.map((les, index) => (
                                    <button
                                        key={les.id}
                                        onClick={() => setSelectedLesson({
                                            moduleId: selectedModule,
                                            chapterId: chapter.id,
                                            lessonId: les.id
                                        })}
                                        className="w-full flex items-center justify-between p-3 bg-dark-800/50 rounded-lg hover:bg-dark-700 transition-colors group"
                                    >
                                        <div className="flex items-center space-x-3">
                                            <span className="w-6 h-6 rounded-full bg-dark-600 flex items-center justify-center text-xs text-dark-400">
                                                {index + 1}
                                            </span>
                                            <span className="text-white">{les.title}</span>
                                            {les.has_quiz && (
                                                <span className="px-2 py-0.5 text-xs bg-accent-500/20 text-accent-400 rounded">Quiz</span>
                                            )}
                                        </div>
                                        <Play className="w-4 h-4 text-dark-500 group-hover:text-primary-400 transition-colors" />
                                    </button>
                                ))}
                            </div>
                        </div>
                    ))}
                </div>

                {/* External Resources */}
                {detail.external_resources && detail.external_resources.length > 0 && (
                    <div className="mt-8">
                        <h2 className="text-xl font-semibold text-white mb-4">Additional Resources</h2>
                        <div className="grid md:grid-cols-2 gap-4">
                            {detail.external_resources.map((resource, i) => (
                                <a
                                    key={i}
                                    href={resource.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="glass-card flex items-center justify-between hover:border-primary-500/50 transition-colors"
                                >
                                    <div>
                                        <h3 className="text-white font-medium">{resource.title}</h3>
                                        <span className="text-xs text-dark-400 capitalize">{resource.type}</span>
                                    </div>
                                    <ExternalLink className="w-5 h-5 text-dark-400" />
                                </a>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        )
    }

    // Main modules list
    return (
        <div className="max-w-7xl mx-auto px-4 py-8 animate-fade-in">
            {/* Header */}
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-white mb-2">Learn Investing</h1>
                <p className="text-dark-400">Master the stock market with interactive courses from top sources</p>
            </div>

            {/* Primary Sources Banner */}
            <div className="glass-card mb-8 bg-gradient-to-r from-primary-500/10 to-accent-500/10">
                <h2 className="text-lg font-semibold text-white mb-4">📚 Powered by Top Learning Resources</h2>
                <div className="grid md:grid-cols-4 gap-4">
                    {resources?.primary_sources?.map((source: { name: string; url: string; type: string }) => (
                        <a
                            key={source.name}
                            href={source.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="flex items-center space-x-2 p-3 bg-dark-800/50 rounded-lg hover:bg-dark-700 transition-colors"
                        >
                            <BookOpen className="w-4 h-4 text-primary-400" />
                            <span className="text-sm text-white">{source.name}</span>
                            <ExternalLink className="w-3 h-3 text-dark-400" />
                        </a>
                    )) || (
                            <>
                                <a href="https://zerodha.com/varsity/" target="_blank" rel="noopener noreferrer"
                                    className="flex items-center space-x-2 p-3 bg-dark-800/50 rounded-lg hover:bg-dark-700 transition-colors">
                                    <BookOpen className="w-4 h-4 text-primary-400" />
                                    <span className="text-sm text-white">Zerodha Varsity</span>
                                    <ExternalLink className="w-3 h-3 text-dark-400" />
                                </a>
                                <a href="https://www.investopedia.com/simulator/" target="_blank" rel="noopener noreferrer"
                                    className="flex items-center space-x-2 p-3 bg-dark-800/50 rounded-lg hover:bg-dark-700 transition-colors">
                                    <Target className="w-4 h-4 text-accent-400" />
                                    <span className="text-sm text-white">Investopedia Simulator</span>
                                    <ExternalLink className="w-3 h-3 text-dark-400" />
                                </a>
                                <a href="https://chartschool.stockcharts.com/" target="_blank" rel="noopener noreferrer"
                                    className="flex items-center space-x-2 p-3 bg-dark-800/50 rounded-lg hover:bg-dark-700 transition-colors">
                                    <LineChart className="w-4 h-4 text-purple-400" />
                                    <span className="text-sm text-white">StockCharts ChartSchool</span>
                                    <ExternalLink className="w-3 h-3 text-dark-400" />
                                </a>
                                <a href="https://www.nseindia.com/learn" target="_blank" rel="noopener noreferrer"
                                    className="flex items-center space-x-2 p-3 bg-dark-800/50 rounded-lg hover:bg-dark-700 transition-colors">
                                    <Award className="w-4 h-4 text-green-400" />
                                    <span className="text-sm text-white">NSE India</span>
                                    <ExternalLink className="w-3 h-3 text-dark-400" />
                                </a>
                            </>
                        )}
                </div>
            </div>

            {/* Learning Modules */}
            <h2 className="text-xl font-semibold text-white mb-4">Learning Modules</h2>
            {modulesLoading ? (
                <div className="grid md:grid-cols-2 gap-6">
                    {[1, 2, 3, 4].map((i) => (
                        <div key={i} className="glass-card animate-pulse">
                            <div className="h-12 w-12 bg-dark-700 rounded-xl mb-4" />
                            <div className="h-6 bg-dark-700 rounded w-3/4 mb-2" />
                            <div className="h-4 bg-dark-700 rounded w-1/2" />
                        </div>
                    ))}
                </div>
            ) : (
                <div className="grid md:grid-cols-2 gap-6">
                    {modules.map((module) => {
                        const IconComponent = iconMap[module.icon] || BookOpen

                        return (
                            <button
                                key={module.id}
                                onClick={() => setSelectedModule(module.id)}
                                className="glass-card card-hover text-left group"
                            >
                                <div className="flex items-start justify-between">
                                    <div className={`w-14 h-14 rounded-xl bg-gradient-to-br ${module.color} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                                        <IconComponent className="w-7 h-7 text-white" />
                                    </div>
                                    <ChevronRight className="w-5 h-5 text-dark-500 group-hover:text-primary-400 group-hover:translate-x-1 transition-all" />
                                </div>
                                <h3 className="text-xl font-semibold text-white mb-1">{module.title}</h3>
                                <p className="text-primary-400 text-sm mb-3">{module.subtitle}</p>
                                <p className="text-dark-400 text-sm mb-4 line-clamp-2">{module.description}</p>
                                <div className="flex items-center gap-4 text-sm text-dark-500">
                                    <span>{module.chapters_count} chapters</span>
                                    <span>•</span>
                                    <span>{module.lessons_count} lessons</span>
                                    <span>•</span>
                                    <span>{module.total_duration} min</span>
                                </div>
                                <div className="mt-4 pt-4 border-t border-dark-700">
                                    <span className="text-xs text-dark-400">Source: {module.source}</span>
                                </div>
                            </button>
                        )
                    })}
                </div>
            )}

            {/* Tools Section */}
            {resources?.tools && (
                <div className="mt-12">
                    <h2 className="text-xl font-semibold text-white mb-4">🛠️ Useful Tools</h2>
                    <div className="grid md:grid-cols-4 gap-4">
                        {resources.tools.map((tool: { name: string; url: string; purpose: string }) => (
                            <a
                                key={tool.name}
                                href={tool.url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="glass-card hover:border-primary-500/50 transition-colors"
                            >
                                <h3 className="text-white font-medium mb-1">{tool.name}</h3>
                                <p className="text-dark-400 text-sm">{tool.purpose}</p>
                            </a>
                        ))}
                    </div>
                </div>
            )}

            {/* Certifications Section */}
            {resources?.certifications && (
                <div className="mt-8">
                    <h2 className="text-xl font-semibold text-white mb-4">🎓 Certifications</h2>
                    <div className="grid md:grid-cols-3 gap-4">
                        {resources.certifications.map((cert: { name: string; provider: string; url: string }) => (
                            <a
                                key={cert.name}
                                href={cert.url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="glass-card flex items-center space-x-4 hover:border-accent-500/50 transition-colors"
                            >
                                <Award className="w-8 h-8 text-accent-400 flex-shrink-0" />
                                <div>
                                    <h3 className="text-white font-medium">{cert.name}</h3>
                                    <p className="text-dark-400 text-sm">{cert.provider}</p>
                                </div>
                            </a>
                        ))}
                    </div>
                </div>
            )}
        </div>
    )
}

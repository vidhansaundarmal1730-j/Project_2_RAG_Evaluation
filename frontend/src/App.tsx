
import { lazy, Suspense, useCallback, useEffect, useState } from 'react'
import axios from 'axios'
import {
  Activity,
  BarChart3,
  BrainCircuit,
  CheckCircle2,
  Clock3,
  Database,
  FileText,
  LayoutDashboard,
  Play,
  RefreshCw,
  Search,
  ShieldCheck,
  TrendingUp,
  XCircle,
} from 'lucide-react'
const PerformanceChart = lazy(() => import('./PerformanceChart'))
import './App.css'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
interface MetricResult {
  id: string
  metric_name: string
  score: number
}

interface QuestionResult {
  id: string
  question_id: string
  question: string
  answer: string
  faithfulness_score: number
  answer_relevancy_score: number
  context_precision_score: number
  context_recall_score: number
  latency_seconds: number
  retrieved_context_count: number
}

interface EvaluationRun {
  id: string
  name: string
  description?: string
  status: string
  created_at: string
  results: MetricResult[]
}

interface EvaluationDetail extends EvaluationRun {
  question_results: QuestionResult[]
}

function formatScore(value: number) {
  return `${(value * 100).toFixed(1)}%`
}

function App() {
  const [runs, setRuns] = useState<EvaluationRun[]>([])
  const [selectedRun, setSelectedRun] =
    useState<EvaluationDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [running, setRunning] = useState(false)
  const [error, setError] = useState('')
  const [activePage, setActivePage] = useState('Overview')
  const [search, setSearch] = useState('')

  const fetchRuns = useCallback(async () => {
    try {
      setError('')
      const response = await axios.get(`${API_URL}/evaluations/`)
      setRuns(response.data.runs ?? [])
    } catch {
      setError(
        'Unable to connect to the backend. Check that FastAPI is running.',
      )
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void fetchRuns()
  }, [fetchRuns])

  const openRun = async (id: string) => {
    try {
      setError('')
      const response = await axios.get<EvaluationDetail>(
        `${API_URL}/evaluations/${id}`,
      )
      setSelectedRun(response.data)
      setActivePage('Question Analysis')
    } catch {
      setError('Unable to load evaluation details.')
    }
  }

  const startEvaluation = async () => {
    try {
      setRunning(true)
      setError('')

      await axios.post(`${API_URL}/evaluations/run`, {
        name: `Evaluation ${new Date().toLocaleString()}`,
        description: 'Started from the observability dashboard.',
      })

      await fetchRuns()
      setActivePage('Overview')
    } catch (err) {
      const message = axios.isAxiosError(err)
        ? err.response?.data?.detail
        : null
      setError(message || 'Evaluation failed. Check backend logs.')
    } finally {
      setRunning(false)
    }
  }

  const latestRun = runs[0]

  const getMetric = (run: EvaluationRun | undefined, name: string) =>
    run?.results.find((item) => item.metric_name === name)?.score ?? null

  const averageScore = (run: EvaluationRun | undefined) => {
    const names = [
      'faithfulness',
      'answer_relevancy',
      'context_precision',
      'context_recall',
    ]
    const scores = names
      .map((name) => getMetric(run, name))
      .filter((score): score is number => score !== null)

    return scores.length
      ? scores.reduce((sum, score) => sum + score, 0) / scores.length
      : null
  }

  const chartData = [...runs]
    .reverse()
    .map((run, index) => ({
      name: `Run ${index + 1}`,
      faithfulness: getMetric(run, 'faithfulness') ?? 0,
      relevancy: getMetric(run, 'answer_relevancy') ?? 0,
      precision: getMetric(run, 'context_precision') ?? 0,
      recall: getMetric(run, 'context_recall') ?? 0,
    }))

  const filteredRuns = runs.filter((run) =>
    run.name.toLowerCase().includes(search.toLowerCase()),
  )

  const navigation = [
    { name: 'Overview', icon: LayoutDashboard },
    { name: 'Evaluations', icon: BarChart3 },
    { name: 'Question Analysis', icon: Search },
  ]

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <BrainCircuit size={25} />
          </div>
          <div>
            <h2>RAG<span>Scope</span></h2>
            <p>Evaluation Platform</p>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav className="navigation">
          {navigation.map(({ name, icon: Icon }) => (
            <button
              key={name}
              className={`nav-item ${activePage === name ? 'active' : ''}`}
              onClick={() => setActivePage(name)}
            >
              <Icon size={19} />
              <span>{name}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span className="status-dot" />
            <div>
              <strong>System Monitor</strong>
              <p>Backend connection</p>
            </div>
          </div>
          <div className="sidebar-footer">
            <Activity size={16} />
            <span>RAGScope v1.0</span>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <div className="breadcrumb">Workspace / {activePage}</div>
            <h1>
              {activePage === 'Overview'
                ? 'Dashboard Overview'
                : activePage}
            </h1>
          </div>
          <div className="topbar-actions">
            <button
              className="icon-button"
              title="Refresh data"
              onClick={() => void fetchRuns()}
            >
              <RefreshCw size={18} />
            </button>
            <div className="user-avatar">R</div>
          </div>
        </header>

        {error && (
          <div className="error-banner">
            <XCircle size={18} />
            <span>{error}</span>
            <button onClick={() => setError('')}>Dismiss</button>
          </div>
        )}

        {activePage === 'Overview' && (
          <>
            <section className="welcome-section">
              <div>
                <div className="eyebrow">
                  <span className="status-dot" />
                  AI OBSERVABILITY
                </div>
                <h2>Monitor your RAG performance.</h2>
                <p>
                  Evaluate quality, track experiments and understand
                  your retrieval pipeline.
                </p>
              </div>
              <button
                className="primary-button"
                onClick={() => void startEvaluation()}
                disabled={running}
              >
                {running ? (
                  <RefreshCw className="spin" size={17} />
                ) : (
                  <Play size={17} />
                )}
                {running ? 'Running evaluation...' : 'Run evaluation'}
              </button>
            </section>

            <section className="stats-grid">
              <StatCard
                title="Total Evaluations"
                value={loading ? '...' : String(runs.length)}
                subtitle="Saved evaluation runs"
                icon={BarChart3}
              />
              <StatCard
                title="Average RAG Score"
                value={
                  averageScore(latestRun) === null
                    ? '—'
                    : formatScore(averageScore(latestRun)!)
                }
                subtitle="Latest evaluation"
                icon={TrendingUp}
              />
              <StatCard
                title="Faithfulness"
                value={
                  getMetric(latestRun, 'faithfulness') === null
                    ? '—'
                    : formatScore(getMetric(latestRun, 'faithfulness')!)
                }
                subtitle="Latest evaluation"
                icon={ShieldCheck}
              />
              <StatCard
                title="Latest Latency"
                value={
                  getMetric(latestRun, 'average_latency_seconds') === null
                    ? '—'
                    : `${getMetric(latestRun, 'average_latency_seconds')!.toFixed(2)}s`
                }
                subtitle="Average response time"
                icon={Clock3}
              />
            </section>

            <section className="content-grid">
              <div className="panel chart-panel">
                <div className="panel-heading">
                  <div>
                    <h3>Evaluation Performance</h3>
                    <p>Metric scores across saved evaluation runs</p>
                  </div>
                  <span className="panel-tag">Historical data</span>
                </div>

                {chartData.length === 0 ? (
                  <EmptyState
                    icon={BarChart3}
                    title="No performance data yet"
                    message="Run your first evaluation to populate this chart."
                  />
                ) : (
                <Suspense
  fallback={
    <div className="chart-container">
      <p>Loading performance chart...</p>
    </div>
  }
>
  <PerformanceChart data={chartData} />
</Suspense>
                )}

                <div className="chart-legend">
                  <span><i className="purple" />Faithfulness</span>
                  <span><i className="green" />Answer Relevancy</span>
                  <span><i className="orange" />Context Precision</span>
                  <span><i className="blue" />Context Recall</span>
                </div>
              </div>

              <div className="panel metrics-panel">
                <div className="panel-heading">
                  <div>
                    <h3>Latest Metrics</h3>
                    <p>Most recent evaluation</p>
                  </div>
                  <ShieldCheck size={20} className="muted-icon" />
                </div>
                {[
                  ['Faithfulness', 'faithfulness'],
                  ['Answer Relevancy', 'answer_relevancy'],
                  ['Context Precision', 'context_precision'],
                  ['Context Recall', 'context_recall'],
                ].map(([label, key]) => {
                  const score = getMetric(latestRun, key)
                  return (
                    <div className="metric-row" key={key}>
                      <div className="metric-label">
                        <span>{label}</span>
                        <strong>
                          {score === null ? '—' : formatScore(score)}
                        </strong>
                      </div>
                      <div className="progress-track">
                        <div
                          className="progress-fill"
                          style={{ width: `${(score ?? 0) * 100}%` }}
                        />
                      </div>
                    </div>
                  )
                })}
              </div>
            </section>

            <EvaluationTable
              runs={filteredRuns.slice(0, 5)}
              search={search}
              setSearch={setSearch}
              onOpen={openRun}
              loading={loading}
            />
          </>
        )}

        {activePage === 'Evaluations' && (
          <EvaluationTable
            runs={filteredRuns}
            search={search}
            setSearch={setSearch}
            onOpen={openRun}
            loading={loading}
          />
        )}

        {activePage === 'Question Analysis' && (
          <section className="panel question-panel">
            <div className="panel-heading">
              <div>
                <h3>Question-level analysis</h3>
                <p>Inspect individual RAG answers and metric scores</p>
              </div>
              <FileText size={20} className="muted-icon" />
            </div>

            {!selectedRun ? (
              <EmptyState
                icon={Database}
                title="Select an evaluation run"
                message="Open a run from the Evaluations page to inspect its questions."
              />
            ) : (
              <>
                <div className="selected-run">
                  <strong>{selectedRun.name}</strong>
                  <span>{selectedRun.question_results.length} questions</span>
                </div>
                {selectedRun.question_results.length === 0 ? (
                  <EmptyState
                    icon={FileText}
                    title="No question results"
                    message="This run has no saved question-level results."
                  />
                ) : (
                  selectedRun.question_results.map((question) => (
                    <div className="question-card" key={question.id}>
                      <div className="question-header">
                        <span className="question-id">
                          {question.question_id}
                        </span>
                        <span className="question-latency">
                          <Clock3 size={14} />
                          {question.latency_seconds.toFixed(2)}s
                        </span>
                      </div>
                      <h4>{question.question}</h4>
                      <p className="answer-text">{question.answer}</p>
                      <div className="question-scores">
                        <Score label="Faithfulness" value={question.faithfulness_score} />
                        <Score label="Relevancy" value={question.answer_relevancy_score} />
                        <Score label="Precision" value={question.context_precision_score} />
                        <Score label="Recall" value={question.context_recall_score} />
                      </div>
                      <p className="context-count">
                        Retrieved contexts: {question.retrieved_context_count}
                      </p>
                    </div>
                  ))
                )}
              </>
            )}
          </section>
        )}
      </main>
    </div>
  )
}

function StatCard({
  title,
  value,
  subtitle,
  icon: Icon,
}: {
  title: string
  value: string
  subtitle: string
  icon: typeof Activity
}) {
  return (
    <div className="stat-card">
      <div className="stat-top">
        <span>{title}</span>
        <div className="stat-icon"><Icon size={19} /></div>
      </div>
      <h2>{value}</h2>
      <p>{subtitle}</p>
    </div>
  )
}

function EmptyState({
  icon: Icon,
  title,
  message,
}: {
  icon: typeof Activity
  title: string
  message: string
}) {
  return (
    <div className="empty-state">
      <div><Icon size={25} /></div>
      <strong>{title}</strong>
      <p>{message}</p>
    </div>
  )
}

function Score({ label, value }: { label: string; value: number }) {
  return (
    <div className="score-item">
      <span>{label}</span>
      <strong>{formatScore(value)}</strong>
    </div>
  )
}

function EvaluationTable({
  runs,
  search,
  setSearch,
  onOpen,
  loading,
}: {
  runs: EvaluationRun[]
  search: string
  setSearch: (value: string) => void
  onOpen: (id: string) => void
  loading: boolean
}) {
  return (
    <section className="panel table-panel">
      <div className="panel-heading table-heading">
        <div>
          <h3>Evaluation History</h3>
          <p>Review and inspect your previous experiments</p>
        </div>
        <div className="search-box">
          <Search size={16} />
          <input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search evaluations..."
          />
        </div>
      </div>

      {loading ? (
        <div className="table-empty">Loading evaluations...</div>
      ) : runs.length === 0 ? (
        <EmptyState
          icon={Database}
          title="No evaluations found"
          message="Start an evaluation to see your experiment history here."
        />
      ) : (
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th>Evaluation</th>
                <th>Date</th>
                <th>Average Score</th>
                <th>Faithfulness</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {runs.map((run) => {
                const average = (() => {
                  const values = [
                    'faithfulness',
                    'answer_relevancy',
                    'context_precision',
                    'context_recall',
                  ]
                    .map((key) =>
                      run.results.find((item) => item.metric_name === key)?.score,
                    )
                    .filter((value): value is number => value !== undefined)
                  return values.length
                    ? values.reduce((sum, value) => sum + value, 0) / values.length
                    : null
                })()
                const faithfulness = run.results.find(
                  (item) => item.metric_name === 'faithfulness',
                )?.score

                return (
                  <tr key={run.id}>
                    <td className="run-name">
                      <div className="run-icon"><BrainCircuit size={17} /></div>
                      <span>{run.name}</span>
                    </td>
                    <td>{new Date(run.created_at).toLocaleDateString()}</td>
                    <td>{average === null ? '—' : formatScore(average)}</td>
                    <td>{faithfulness === undefined ? '—' : formatScore(faithfulness)}</td>
                    <td>
                      <span className={`status-pill ${run.status}`}>
                        <CheckCircle2 size={13} />
                        {run.status}
                      </span>
                    </td>
                    <td>
                      <button
                        className="view-button"
                        onClick={() => onOpen(run.id)}
                      >
                        View details
                      </button>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}

export default App

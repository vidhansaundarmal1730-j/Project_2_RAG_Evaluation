import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/react'
import axios from 'axios'
import App from './App'

vi.mock('axios', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    isAxiosError: vi.fn(),
  },
}))

const mockRun = {
  id: 'run-001',
  name: 'API Verification Test',
  status: 'completed',
  created_at: '2026-12-09T10:00:00Z',
  results: [
    { id: '1', metric_name: 'faithfulness', score: 0.9 },
    { id: '2', metric_name: 'answer_relevancy', score: 0.85 },
    { id: '3', metric_name: 'context_precision', score: 0.8 },
    { id: '4', metric_name: 'context_recall', score: 0.75 },
    { id: '5', metric_name: 'average_latency_seconds', score: 1.5 },
  ],
}

describe('RAGScope Dashboard', () => {
  beforeEach(() => {
    vi.clearAllMocks()

    vi.mocked(axios.get).mockResolvedValue({
      data: {
        total: 1,
        limit: 20,
        offset: 0,
        runs: [mockRun],
      },
    })
  })

  it('renders dashboard branding and overview', async () => {
    render(<App />)

    expect(
      screen.getByRole('heading', { name: 'Dashboard Overview' }),
    ).toBeInTheDocument()

    expect(screen.getByText('RAG')).toBeInTheDocument()
    expect(screen.getByText('Scope')).toBeInTheDocument()

    expect(
      await screen.findByText('API Verification Test'),
    ).toBeInTheDocument()
  })

  it('displays evaluation statistics correctly', async () => {
    render(<App />)

    expect(await screen.findAllByText('82.5%')).toHaveLength(2)

    expect(screen.getAllByText('90.0%').length).toBeGreaterThan(0)
    expect(screen.getAllByText('85.0%').length).toBeGreaterThan(0)
    expect(screen.getAllByText('80.0%').length).toBeGreaterThan(0)
    expect(screen.getAllByText('75.0%').length).toBeGreaterThan(0)
    expect(screen.getAllByText('1.50s').length).toBeGreaterThan(0)

    expect(
      screen.getByText('API Verification Test'),
    ).toBeInTheDocument()
  })

  it('navigates to the evaluations page', async () => {
    render(<App />)

    await screen.findByText('API Verification Test')

    fireEvent.click(
      screen.getByRole('button', { name: 'Evaluations' }),
    )

    expect(
      screen.getByRole('heading', { name: 'Evaluations' }),
    ).toBeInTheDocument()
  })

  it('filters evaluation history using search', async () => {
    render(<App />)

    await screen.findByText('API Verification Test')

    const searchInput = screen.getByPlaceholderText(
      'Search evaluations...',
    )

    fireEvent.change(searchInput, {
      target: { value: 'Not Found' },
    })

    expect(
      screen.getByText('No evaluations found'),
    ).toBeInTheDocument()

    fireEvent.change(searchInput, {
      target: { value: 'API Verification' },
    })

    expect(
      screen.getByText('API Verification Test'),
    ).toBeInTheDocument()
  })

  it('displays an error when the backend is unavailable', async () => {
    vi.mocked(axios.get).mockRejectedValueOnce(
      new Error('Network error'),
    )

    render(<App />)

    expect(
      await screen.findByText(
        'Unable to connect to the backend. Check that FastAPI is running.',
      ),
    ).toBeInTheDocument()
  })
})
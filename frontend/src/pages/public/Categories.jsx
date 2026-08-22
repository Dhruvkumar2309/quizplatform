import { useEffect, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { getCategories } from '../../api/quizApi'
import { useAuth } from '../../hooks/useAuth'
import { getApiErrorMessage } from '../../utils/auth'

export default function Categories() {
  const { isAuthenticated, isAdmin } = useAuth()
  const navigate = useNavigate(); const location = useLocation()
  const [categories, setCategories] = useState([]); const [loading, setLoading] = useState(true); const [error, setError] = useState('')
  useEffect(() => { getCategories().then((response) => setCategories(response.data)).catch((requestError) => setError(getApiErrorMessage(requestError, 'Unable to load categories. Please try again.'))).finally(() => setLoading(false)) }, [])
  const begin = () => navigate(isAuthenticated ? (isAdmin ? '/admin/dashboard' : '/student/dashboard') : '/login', isAuthenticated ? undefined : { state: { from: location, message: 'Please create an account or log in to participate in quizzes.' } })
  return <main className="public-page categories-page"><div className="public-page-heading"><span className="kicker">Explore the library</span><h1>Find your next<br /><em>challenge.</em></h1><p>Browse active quiz categories and choose a direction for your next learning session.</p></div>{loading && <div className="state-panel">Loading categories...</div>}{error && <div className="state-panel error-state" role="alert">{error}</div>}{!loading && !error && categories.length === 0 && <div className="state-panel">No categories are available yet.</div>}<div className="category-grid">{categories.map((category, index) => <article className={`category-card category-tone-${index % 4}`} key={category.id}><span className="category-index">0{index + 1}</span><h2>{category.name}</h2><p>{category.description || 'Build your knowledge with a focused set of questions.'}</p><span className="question-count">{category.question_count ?? '—'} questions</span><div className="category-actions"><button className="dark-button" onClick={begin}>Start quiz <span>↗</span></button><button className="under-link" onClick={() => navigate('/how-it-works')}>Explore</button></div></article>)}</div></main>
}
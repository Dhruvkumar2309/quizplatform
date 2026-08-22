import { Link } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth'
import { getUserLabel } from '../../utils/auth'

const cards = [{ title: 'Start quiz', text: 'Put your knowledge to the test.', icon: '✦' }, { title: 'My performance', text: 'See how your learning is moving.', icon: '↗' }, { title: 'Quiz history', text: 'Review the attempts you have made.', icon: '◷' }, { title: 'Leaderboard', text: 'Find your place among peers.', icon: '♧' }]

export default function StudentDashboard() {
  const { user } = useAuth()
  return <div className="dashboard student-dashboard"><div className="dashboard-heading"><div><span className="kicker">Student dashboard</span><h1>Hello, {getUserLabel(user).split(' ')[0]}.</h1><p className="lead">A little curiosity goes a long way. What will you discover today?</p></div><div className="student-meta"><span>Semester {user?.semester || '—'}</span><span>{user?.enrollment_id || 'Roll No. pending'}</span></div></div><section className="section-heading"><div><span className="kicker">Your learning space</span><h2>Make your next attempt count.</h2></div><span className="progress-note">QuizSphere preview</span></section><div className="feature-grid">{cards.map((card, index) => <Link className={`feature-card card-${index}`} to="/student/dashboard" key={card.title}><span className="card-icon">{card.icon}</span><span><h3>{card.title}</h3><p>{card.text}</p></span><span className="card-arrow" aria-hidden="true">↗</span></Link>)}</div></div>
}
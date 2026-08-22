import { Link } from 'react-router-dom'
import { getUserLabel } from '../../utils/auth'
import { useAuth } from '../../hooks/useAuth'

const metrics = [{ label: 'Total students', value: '—', accent: 'teal' }, { label: 'Total questions', value: '—', accent: 'yellow' }, { label: 'Quiz attempts', value: '—', accent: 'coral' }, { label: 'Average accuracy', value: '—', accent: 'blue' }]
const adminLinks = ['Students', 'Questions', 'Categories', 'Attempts', 'Reports']

export default function AdminDashboard() {
  const { user } = useAuth()
  return <div className="dashboard admin-dashboard"><div className="dashboard-heading"><div><span className="kicker">Good morning, {getUserLabel(user).split(' ')[0]}</span><h1>Platform overview</h1><p className="lead">Keep a clear view of what is happening across the quiz platform.</p></div><span className="status-pill"><i /> System ready</span></div><div className="metric-grid">{metrics.map((metric) => <div className={`metric-card ${metric.accent}`} key={metric.label}><p>{metric.label}</p><strong>{metric.value}</strong><span>Connect analytics in the next phase</span></div>)}</div><section className="admin-links-section"><div className="section-heading"><div><span className="kicker">Manage platform</span><h2>Quick access</h2></div></div><div className="admin-link-grid">{adminLinks.map((label) => <Link to="/admin/dashboard" key={label}><span>{label}</span><span aria-hidden="true">↗</span></Link>)}</div></section></div>
}
export default function Placeholder({ title, eyebrow = 'Coming next' }) {
  return <main className="public-page placeholder-page"><span className="kicker">{eyebrow}</span><h1>{title}</h1><p>This workspace is prepared for the next phase of the QuizSphere experience.</p></main>
}
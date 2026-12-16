import { Link } from "react-router-dom";
import "./Footer.css";

const FOOTER_LINKS = [
  { label: "Home", to: "/" },
  { label: "Discover", to: "/discover" },
  { label: "How It Works", to: "/how-it-works" },
  { label: "About", to: "/about" },
];

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        <div className="footer-grid">
          <div className="footer-brand">
            <Link to="/" className="footer-logo">
              <span>StyleSync</span>
              <span className="navbar-brand-dot" aria-hidden="true" />
            </Link>
            <p className="footer-description">
              AI-powered clothing recognition paired with curated colour and
              category mix-and-match recommendations.
            </p>
          </div>

          <nav className="footer-nav" aria-label="Footer navigation">
            {FOOTER_LINKS.map((item) => (
              <Link key={item.to} to={item.to} className="footer-link">
                {item.label}
              </Link>
            ))}
          </nav>
        </div>

        <div className="footer-bottom">
          <span>© {new Date().getFullYear()} StyleSync</span>
          <span>Powered by MobileNetV2 &amp; Hybrid Fashion Rules</span>
        </div>
      </div>
    </footer>
  );
}

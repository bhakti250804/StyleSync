import { ArrowRight, Layers, Palette, Shirt, Sparkles } from "lucide-react";
import Button from "../common/Button.jsx";
import "./HeroSection.css";

export default function HeroSection() {
  return (
    <section className="hero">
      <div className="container hero-grid">
        <div>
          <span className="hero-eyebrow">
            <Sparkles size={14} />
            AI-Curated Wardrobe Styling
          </span>
          <h1 className="hero-title">Your Style. Smarter Choices.</h1>
          <p className="hero-subtitle">
            Upload a photo of any clothing piece and let StyleSync recognize its
            category, extract its dominant colour, and pair it with
            complementary pieces from our curated fashion catalog.
          </p>

          <div className="hero-actions">
            <Button to="/discover" variant="primary" size="lg">
              Find My Style
              <ArrowRight size={18} />
            </Button>
            <Button to="/how-it-works" variant="secondary" size="lg">
              Explore How It Works
            </Button>
          </div>
        </div>

        {/* Minimalist fashion-editorial composition */}
        <div className="hero-visual" aria-hidden="true">
          <div className="hero-card hero-card-tall">
            <div>
              <span className="hero-card-label">Lookbook Engine</span>
              <h3 style={{ marginTop: "10px" }}>
                From Single Piece to Complete Outfit
              </h3>
            </div>
            <div>
              <Shirt size={34} strokeWidth={1.5} color="#C98268" />
              <p className="hero-card-muted" style={{ marginTop: "12px" }}>
                MobileNetV2 visual recognition paired with colour harmony and
                occasion-aware styling rules.
              </p>
            </div>
          </div>

          <div className="hero-card">
            <span className="hero-icon-badge">
              <Palette size={18} />
            </span>
            <div>
              <h4 className="hero-card-title">Colour Harmony</h4>
              <p className="hero-card-desc">
                Balances neutrals and statement tones effortlessly.
              </p>
            </div>
            <div className="hero-swatch-row">
              <span className="hero-swatch" style={{ backgroundColor: "#252923" }} />
              <span className="hero-swatch" style={{ backgroundColor: "#87917A" }} />
              <span className="hero-swatch" style={{ backgroundColor: "#C98268" }} />
              <span className="hero-swatch" style={{ backgroundColor: "#E6DED2" }} />
            </div>
          </div>

          <div className="hero-card">
            <span className="hero-icon-badge">
              <Layers size={18} />
            </span>
            <div>
              <h4 className="hero-card-title">Smart Pairings</h4>
              <p className="hero-card-desc">
                Matches tops, bottoms, footwear, and accessories.
              </p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

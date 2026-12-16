import { ArrowRight, Layers, Palette, ScanSearch, ShoppingBag } from "lucide-react";
import HeroSection from "../components/home/HeroSection.jsx";
import Button from "../components/common/Button.jsx";
import "./HomePage.css";

const WORKFLOW_STEPS = [
  {
    number: "01",
    title: "Upload Your Clothing Image",
    description:
      "Drag and drop or select a clear photo of a shirt, jeans, dress, jacket, shoes, or accessory.",
  },
  {
    number: "02",
    title: "AI Identifies Your Piece",
    description:
      "Our MobileNetV2 classifier predicts the clothing category while image analysis extracts its dominant colour.",
  },
  {
    number: "03",
    title: "Receive Curated Pairings",
    description:
      "StyleSync ranks complementary wardrobe items using category compatibility, colour harmony, and occasion rules.",
  },
];

const FEATURES = [
  {
    icon: ScanSearch,
    title: "AI-Powered Recognition",
    description:
      "Transfer-learned MobileNetV2 model trained to classify 14 core fashion categories accurately.",
  },
  {
    icon: Palette,
    title: "Smart Colour Matching",
    description:
      "Independent HSV dominant-colour detection pairs garments with harmonious neutral or accent shades.",
  },
  {
    icon: Layers,
    title: "Complementary Outfits",
    description:
      "Hybrid rule-based and metadata scoring builds balanced, mix-and-match recommendations.",
  },
  {
    icon: ShoppingBag,
    title: "Verified Product Discovery",
    description:
      "Browse real items from a cleaned fashion catalog with verified product imagery and attributes.",
  },
];

export default function HomePage() {
  return (
    <>
      <HeroSection />

      {/* How It Works Preview */}
      <section className="section">
        <div className="container">
          <div className="section-header">
            <span className="section-eyebrow">How It Works</span>
            <h2 className="section-title">Three Simple Steps to a Cohesive Look</h2>
            <p className="section-subtitle">
              Designed to take guesswork out of daily outfit pairing without
              clutter.
            </p>
          </div>

          <div className="steps-grid">
            {WORKFLOW_STEPS.map((step) => (
              <article key={step.number} className="surface-card step-card">
                <span className="step-number">{step.number}</span>
                <h3 className="step-title">{step.title}</h3>
                <p className="step-desc">{step.description}</p>
              </article>
            ))}
          </div>
        </div>
      </section>

      {/* Core Features */}
      <section className="section features-section">
        <div className="container">
          <div className="section-header">
            <span className="section-eyebrow">Capabilities</span>
            <h2 className="section-title">Thoughtful Styling, Powered by Data</h2>
            <p className="section-subtitle">
              Every recommendation combines visual recognition with transparent
              fashion compatibility scoring.
            </p>
          </div>

          <div className="features-grid">
            {FEATURES.map((feature) => {
              const IconComponent = feature.icon;
              return (
                <article key={feature.title} className="feature-card">
                  <span className="feature-icon">
                    <IconComponent size={20} strokeWidth={1.75} />
                  </span>
                  <h3 className="feature-title">{feature.title}</h3>
                  <p className="feature-desc">{feature.description}</p>
                </article>
              );
            })}
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className="section">
        <div className="container">
          <div className="cta-banner">
            <div>
              <h2>Ready to Style Your First Piece?</h2>
              <p>
                Upload any clothing item and explore curated outfit matches
                tailored to its category and colour.
              </p>
            </div>
            <Button to="/discover" variant="outline" size="lg" className="cta-button-light">
              Upload Your Image
              <ArrowRight size={18} />
            </Button>
          </div>
        </div>
      </section>
    </>
  );
}

import { ArrowRight } from "lucide-react";
import Button from "../components/common/Button.jsx";
import "./AboutPage.css";

const TECH_STACK = [
  {
    group: "Deep Learning & Vision",
    items: ["TensorFlow", "Keras", "MobileNetV2", "Transfer Learning", "Pillow (PIL)", "NumPy"],
  },
  {
    group: "Backend & Data",
    items: ["Python", "FastAPI", "Uvicorn", "Pydantic", "Pandas", "Scikit-learn"],
  },
  {
    group: "Frontend",
    items: ["React.js", "Vite", "React Router", "Axios", "CSS3", "Lucide Icons"],
  },
];

export default function AboutPage() {
  return (
    <section className="section">
      <div className="container">
        <div className="section-header">
          <span className="section-eyebrow">About StyleSync</span>
          <h1 className="section-title">Intelligent Wardrobe Mix &amp; Match</h1>
          <p className="section-subtitle">
            StyleSync bridges computer vision and curated fashion rules to turn
            a single garment image into a cohesive outfit recommendation.
          </p>
        </div>

        <div className="about-grid">
          <article className="surface-card about-card">
            <h2>What StyleSync Is &amp; The Problem It Solves</h2>
            <p>
              Shoppers and everyday dressers often own or browse a single item—such
              as blue jeans or a patterned shirt—and wonder what pairs cleanly
              with it. StyleSync removes that guesswork by recognizing the item
              from a photo and surfacing complementary pieces across categories
              and colours.
            </p>
          </article>

          <article className="surface-card about-card">
            <h2>Dataset &amp; Catalog Curation</h2>
            <p>
              Built on a cleaned catalog of 38,889 verified fashion items across
              Apparel, Footwear, and Accessories. Non-outfit items are filtered
              out, missing metadata is handled cleanly, and every image path is
              validated before serving recommendations.
            </p>
          </article>

          <article className="surface-card about-card">
            <h2>AI / ML Classification Approach</h2>
            <p>
              Uses pretrained MobileNetV2 (ImageNet weights, frozen base layers)
              with a custom GlobalAveragePooling2D, Dense ReLU, Dropout, and
              Softmax head trained across 14 clothing categories—achieving 88.71%
              accuracy on 4,020 unseen test images.
            </p>
          </article>

          <article className="surface-card about-card">
            <h2>Hybrid Recommendation Approach</h2>
            <p>
              Combines externalized fashion compatibility rules with weighted
              content-based scoring (category priority, colour harmony, occasion,
              and gender/season). Every recommendation includes a clear
              explanation rather than black-box guesses.
            </p>
          </article>
        </div>

        <div className="stack-section">
          <h2>Technology Stack</h2>
          <div className="stack-columns">
            {TECH_STACK.map((section) => (
              <div key={section.group} className="stack-group">
                <h3>{section.group}</h3>
                <div className="stack-tags">
                  {section.items.map((item) => (
                    <span key={item} className="stack-tag">
                      {item}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div style={{ display: "flex", gap: "14px", flexWrap: "wrap" }}>
          <Button to="/discover" variant="primary" size="lg">
            Find My Style
            <ArrowRight size={18} />
          </Button>
          <Button to="/how-it-works" variant="secondary" size="lg">
            Explore Workflow
          </Button>
        </div>
      </div>
    </section>
  );
}

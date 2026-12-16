import {
  ArrowRight,
  Cpu,
  Palette,
  ShoppingBag,
  SlidersHorizontal,
  UploadCloud,
} from "lucide-react";
import Button from "../components/common/Button.jsx";
import "./HowItWorksPage.css";

const STEPS = [
  {
    step: "Step 01",
    icon: UploadCloud,
    title: "Upload a Clothing Image",
    description:
      "You upload a JPG, JPEG, PNG, or WEBP photo of a single clothing piece. The backend validates the file type, size, and readability before processing.",
  },
  {
    step: "Step 02",
    icon: Cpu,
    title: "MobileNetV2 Identifies the Category",
    description:
      "The image is converted to RGB, resized to 224 × 224, and passed into a pretrained MobileNetV2 neural network with a custom classification head covering 14 fashion categories.",
  },
  {
    step: "Step 03",
    icon: Palette,
    title: "Attribute & Dominant Colour Extraction",
    description:
      "An independent image-processing module inspects the center garment pixels in HSV colour space—filtering out plain studio backgrounds—to detect the dominant colour.",
  },
  {
    step: "Step 04",
    icon: SlidersHorizontal,
    title: "Hybrid Rule & Metadata Scoring",
    description:
      "The recommendation engine filters compatible categories and scores catalog items using configurable weights: Category compatibility (40%), Colour harmony (30%), Occasion/Usage (20%), and Gender/Season (10%).",
  },
  {
    step: "Step 05",
    icon: ShoppingBag,
    title: "Curated Product Recommendations",
    description:
      "StyleSync verifies that every recommended product image exists on disk and returns the top-ranked matches with compatibility scores and clear pairing explanations.",
  },
];

export default function HowItWorksPage() {
  return (
    <section className="section">
      <div className="container">
        <div className="section-header">
          <span className="section-eyebrow">Workflow &amp; Architecture</span>
          <h1 className="section-title">How StyleSync Pairs Your Outfits</h1>
          <p className="section-subtitle">
            StyleSync combines deep learning image classification with
            transparent, rule-based fashion compatibility scoring.
          </p>
        </div>

        <div className="workflow-list">
          {STEPS.map((item) => {
            const IconComponent = item.icon;
            return (
              <article key={item.step} className="surface-card workflow-item">
                <div className="workflow-badge">
                  <IconComponent size={24} strokeWidth={1.75} />
                </div>
                <div>
                  <p className="workflow-step-label">{item.step}</p>
                  <h2 className="workflow-title">{item.title}</h2>
                  <p className="workflow-desc">{item.description}</p>
                </div>
              </article>
            );
          })}
        </div>

        <div className="distinction-grid">
          <div className="distinction-card ai">
            <h3>AI Vision: Category Classification Only</h3>
            <p>
              MobileNetV2 is trained strictly to recognize what clothing item is
              in the uploaded image (for example, Jeans, Shirts, Dresses, or
              Watches). It does not predict outfit compatibility on its own.
            </p>
          </div>
          <div className="distinction-card rules">
            <h3>Hybrid Engine: Transparent Pairing Rules</h3>
            <p>
              Complementary items are selected by combining fashion category and
              colour compatibility rules with weighted metadata scoring across
              our cleaned fashion catalog.
            </p>
          </div>
        </div>

        <div className="how-cta">
          <div>
            <h3 style={{ fontSize: "1.35rem", marginBottom: "4px" }}>
              See the pipeline in action
            </h3>
            <p style={{ color: "var(--text-muted)", fontSize: "0.94rem" }}>
              Upload an item on the Discover page to inspect live predictions
              and outfit matches.
            </p>
          </div>
          <Button to="/discover" variant="primary" size="lg">
            Try Discover Now
            <ArrowRight size={18} />
          </Button>
        </div>
      </div>
    </section>
  );
}


import { useState } from "react";
import {
  BrainCircuit,
  Activity,
  TrendingUp,
  TrendingDown,
  Info,
  SlidersHorizontal,
  Lightbulb,
  ShieldCheck
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from "recharts";

const shapData = [
  { feature: "Hemoglobin (Hb)", impact: 0.32 },
  { feature: "Donation Interval", impact: 0.25 },
  { feature: "MCV", impact: 0.18 },
  { feature: "RBC Count", impact: -0.14 },
  { feature: "Age", impact: 0.08 }
];

export default function Explainability() {
  const [hb, setHb] = useState(12.5);
  const [mcv, setMcv] = useState(85);
  const [interval, setInterval] = useState(120);

  // Demonstration only. Replace with trained model predictions later.
  const demoRisk = Math.max(
    5,
    Math.min(
      95,
      Math.round(
        50 +
        (12.5 - hb) * 12 +
        (85 - mcv) * 0.7 -
        (interval - 120) * 0.08
      )
    )
  );

  const getRisk = (risk) => {
    if (risk >= 65) return "Higher";
    if (risk >= 35) return "Moderate";
    return "Lower";
  };

  return (
    <div className="page-container explainability-page">

      <div className="page-header">
        <div>
          <h1>AI Explainability</h1>
          <p>
            Understand model predictions and explore the factors
            influencing donor risk assessments.
          </p>
        </div>
      </div>

      <div className="explainability-info">
        <Info size={20} />
        <p>
          This page currently uses demonstration values.
          Actual SHAP explanations and predictions will be
          connected to the trained machine-learning model.
        </p>
      </div>

      <div className="explainability-section-heading">
        <BrainCircuit size={22} />
        <div>
          <h2>SHAP Analysis</h2>
          <p>Factors influencing the model's prediction</p>
        </div>
      </div>

      <div className="explainability-grid">

        <div className="explainability-card">
          <div className="explainability-card-heading">
            <div>
              <h3>Feature Importance</h3>
              <p>Illustrative feature impact values</p>
            </div>
            <Activity size={21} />
          </div>

          <div className="explainability-chart">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={shapData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                <XAxis type="number" />
                <YAxis
                  type="category"
                  dataKey="feature"
                  width={125}
                  tick={{ fontSize: 11 }}
                />
                <Tooltip />
                <Bar dataKey="impact" fill="#bd344f" radius={[0, 5, 5, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="explainability-card">
          <div className="explainability-card-heading">
            <div>
              <h3>Prediction Explanation</h3>
              <p>Example donor assessment</p>
            </div>
            <Lightbulb size={21} />
          </div>

          <div className="prediction-result">
            <span>Illustrative Risk Category</span>
            <h2>Moderate</h2>
            <p>Example prediction – not a medical decision</p>
          </div>

          <div className="factor-list">
            <div className="factor-item">
              <TrendingUp color="#d45b73" size={19} />
              <div>
                <strong>Hemoglobin</strong>
                <p>Illustrative increasing influence</p>
              </div>
            </div>

            <div className="factor-item">
              <TrendingUp color="#d45b73" size={19} />
              <div>
                <strong>Donation Interval</strong>
                <p>Illustrative increasing influence</p>
              </div>
            </div>

            <div className="factor-item">
              <TrendingDown color="#269b79" size={19} />
              <div>
                <strong>RBC Count</strong>
                <p>Illustrative decreasing influence</p>
              </div>
            </div>
          </div>
        </div>

      </div>

      <div className="explainability-section-heading simulator-heading">
        <SlidersHorizontal size={22} />
        <div>
          <h2>What-If Simulator</h2>
          <p>Explore how changing sample inputs affects the demonstration score</p>
        </div>
      </div>

      <div className="simulator-card">

        <div className="simulator-controls">
          <div className="simulator-title">
            <h3>Adjust Donor Parameters</h3>
            <p>Change the values to see the illustrative score update.</p>
          </div>

          <div className="simulator-field">
            <div className="simulator-label">
              <label>Hemoglobin (Hb)</label>
              <strong>{hb.toFixed(1)} g/dL</strong>
            </div>
            <input
              type="range"
              min="8"
              max="16"
              step="0.1"
              value={hb}
              onChange={(e) => setHb(Number(e.target.value))}
            />
          </div>

          <div className="simulator-field">
            <div className="simulator-label">
              <label>Mean Corpuscular Volume (MCV)</label>
              <strong>{mcv} fL</strong>
            </div>
            <input
              type="range"
              min="60"
              max="110"
              value={mcv}
              onChange={(e) => setMcv(Number(e.target.value))}
            />
          </div>

          <div className="simulator-field">
            <div className="simulator-label">
              <label>Donation Interval</label>
              <strong>{interval} days</strong>
            </div>
            <input
              type="range"
              min="30"
              max="240"
              value={interval}
              onChange={(e) => setInterval(Number(e.target.value))}
            />
          </div>

          <button
            className="reset-simulator"
            onClick={() => {
              setHb(12.5);
              setMcv(85);
              setInterval(120);
            }}
          >
            Reset Values
          </button>
        </div>

        <div className="simulator-result">
          <div className="simulator-result-icon">
            <BrainCircuit size={30} />
          </div>

          <span>Illustrative Model Score</span>
          <h2>{demoRisk}%</h2>

          <div className="risk-label">
            {getRisk(demoRisk)} Risk
          </div>

          <div className="simulator-progress">
            <div style={{ width: `${demoRisk}%` }} />
          </div>

          <p>
            This score is generated using a placeholder formula,
            not a trained prediction model.
          </p>
        </div>

      </div>

      <div className="explainability-disclaimer">
        <ShieldCheck size={21} />
        <p>
          <strong>Decision Support Only:</strong> These illustrative
          results must not be used to approve or reject donors.
          Final eligibility decisions remain with qualified
          blood-bank staff and medical professionals.
        </p>
      </div>

    </div>
  );
}

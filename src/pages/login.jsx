
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {Droplet,Eye,EyeOff,ShieldCheck,Mail,Lock,ArrowRight,Activity} from "lucide-react";
import { homePathFor } from "../authenticate/AuthenticateContext";
import { apiRequest } from "../api";
import loginBackground from "../assets/login-lab.png";

function Login() {
  const [showPassword, setShowPassword] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [mode, setMode] = useState("signin"); 
  const [notice, setNotice] = useState("");
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const user = await apiRequest("/auth/login", {
        method: "POST",
        body: { email, password },
      });
      navigate(homePathFor(user.role), { replace: true });
    } catch (err) {
      setError(err.message);
      setLoading(false);
    }
  };

  const handleForgot = async (e) => {
    e.preventDefault();
    setError("");
    setNotice("");
    setLoading(true);

    try {
      const res = await apiRequest("/auth/forgot-password", {
        method: "POST",
        body: { email },
      });
      setNotice(res.detail);
    } catch (err) {
      setError(
        err.status === 422 ? "Please enter a valid email address." : err.message,
      );
    }
    setLoading(false);
  };

  const switchMode = (next) => {
    setMode(next);
    setError("");
    setNotice("");
    setPassword("");
  };

  return (
    <main className="login-page">

      {/* LEFT BRANDING PANEL */}
      <section
        className="login-brand-panel"
        style={{
          backgroundImage: `
            linear-gradient(
              90deg,
              rgba(255,255,255,0.90),
              rgba(255,255,255,0.72)
            ),
            url(${loginBackground})
          `
        }}
      >

        <div className="brand-content">

          {/* HemoMW Branding */}
          <div className="brand-title-row">
            <div className="brand-icon">
              <Droplet size={35} strokeWidth={2.2} />
            </div>

            <div>
              <h1>HemoMW</h1>
              <p>Blood Bank Intelligence System</p>
            </div>
          </div>

          {/* Heartbeat Divider */}
          <div className="heartbeat">
            <span></span>

            <svg viewBox="0 0 220 35">
              <path
                d="M0 18 H85 L95 18 L103 5 L111 30 L120 0 L130 18 H220"
                fill="none"
                stroke="#dc2626"
                strokeWidth="2"
              />
            </svg>

            <span></span>
          </div>

          {/* Project Description */}
          <div className="brand-description">

            <span className="brand-eyebrow">
              EVERY DROP HAS A PURPOSE
            </span>

            <h2>
              Smarter Blood Bank
              <span> Management.</span>
            </h2>

            <p>
              Bringing donor screening, intelligent inventory
              management, emergency coordination and AI-powered
              insights together in one platform.
            </p>

            <div className="brand-feature-line">

              <div>
                <Activity size={17} />
                <span>Smart Monitoring</span>
              </div>

              <div>
                <Droplet size={17} />
                <span>Blood Inventory</span>
              </div>

              <div>
                <ShieldCheck size={17} />
                <span>Staff Access</span>
              </div>

            </div>
          </div>
        </div>

        {/* Bottom Branding Information */}
        <div className="login-brand-footer">

          <div>
            <span className="footer-label">SYSTEM</span>
            <strong>HEMOMW CORE</strong>
          </div>

          <div>
            <span className="footer-label">MONITORING</span>
            <strong>INTELLIGENT</strong>
          </div>

          <div>
            <span className="footer-label">ACCESS</span>
            <strong>STAFF PORTAL</strong>
          </div>

        </div>

      </section>

      {/* RIGHT LOGIN PANEL */}
      <section className="login-form-panel">

        <div className="login-form-content">

          {/* Mobile Branding */}
          <div className="login-mobile-brand">
            <Droplet size={27} />
            <span>HemoMW</span>
          </div>

          {/* Login Heading */}
          <div className="login-heading">

            <span className="login-eyebrow">
              STAFF PORTAL ACCESS
            </span>

            <h2>{mode === "signin" ? "Welcome Back" : "Forgot Password?"}</h2>

            <p>
              {mode === "signin"
                ? "Sign in to access your blood bank management dashboard."
                : "Enter your work email. The administrator will be notified and will give you a new password."}
            </p>

          </div>

          {/* Login Form */}
          <form
            className="login-form"
            onSubmit={mode === "signin" ? handleLogin : handleForgot}
          >

            <label>Email Address</label>

            <div className="input-wrapper">
              <Mail size={19} />

              <input
                type="email"
                placeholder="Enter your email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                autoComplete="username"
                required
              />
            </div>

            {mode === "signin" && (
              <>
            <label>Password</label>

            <div className="input-wrapper">
              <Lock size={19} />

              <input
                type={showPassword ? "text" : "password"}
                placeholder="Enter your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete="current-password"
                required
              />

              <button
                type="button"
                className="password-toggle"
                onClick={() => setShowPassword(!showPassword)}
                aria-label={
                  showPassword ? "Hide password" : "Show password"
                }
              >
                {showPassword ? (
                  <EyeOff size={19} />
                ) : (
                  <Eye size={19} />
                )}
              </button>
            </div>

            <button
              type="button"
              className="forgot-link"
              onClick={() => switchMode("forgot")}
            >
              Forgot password?
            </button>
              </>
            )}

            {notice && <p className="login-notice" role="status">{notice}</p>}

            {error && (
              <p className="login-error" role="alert">
                {error}
              </p>
            )}

            <button type="submit" className="login-button" disabled={loading}>
              {mode === "signin"
                ? loading ? "Signing In..." : "Sign In"
                : loading ? "Sending..." : "Request Password Reset"}
              <ArrowRight size={19} />
            </button>

            {mode === "forgot" && (
              <button
                type="button"
                className="forgot-link"
                onClick={() => switchMode("signin")}
              >
                Back to sign in
              </button>
            )}

          </form>

          {/* Security Footer */}
          <div className="security-note">
            <ShieldCheck size={17} />
            <span>Authorized Blood Bank Staff Only</span>
          </div>

          <div className="login-bottom-note">
            HemoMW · Blood Bank Intelligence System
          </div>

        </div>

      </section>

    </main>
  );
}

export default Login;

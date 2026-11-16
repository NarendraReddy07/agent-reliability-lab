import { useEffect, useState } from "react";
import { Activity, LockKeyhole, User, Mail, Eye, EyeOff, ShieldCheck } from "lucide-react";
import { toast } from "sonner";
import api, { AUTH_STORAGE_KEY, REFRESH_STORAGE_KEY, USERNAME_STORAGE_KEY, getApiError, waitForBackend } from "../lib/api";

export default function Login({ onAuthenticated }) {
  const [mode, setMode] = useState("login");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [resendEmail, setResendEmail] = useState("");
  const [resendMode, setResendMode] = useState(false);
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [connectionStatus, setConnectionStatus] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  useEffect(() => {
    const token = new URLSearchParams(window.location.search).get("token");
    if (!token) return;
    setLoading(true);
    api.post("/auth/verify-email", { token })
      .then((response) => { setMode("login"); setNotice(response.data.message); window.history.replaceState({}, "", window.location.pathname); })
      .catch((err) => setError(getApiError(err)))
      .finally(() => setLoading(false));
  }, []);

  async function handleResendVerification(event) {
    event.preventDefault(); setLoading(true); setError(""); setNotice("");
    try {
      await waitForBackend(setConnectionStatus);
      const response = await api.post("/auth/resend-verification", { email: resendEmail.trim() });
      setNotice(response.data.message || "If the address is eligible, a verification email will be sent.");
      setResendMode(false);
    } catch (err) { setError(getApiError(err)); }
    finally { setLoading(false); setConnectionStatus(""); }
  }

  async function handleSubmit(event) {
    event.preventDefault(); setLoading(true); setError(""); setNotice("");
    try {
      await waitForBackend(setConnectionStatus);
      if (mode === "register") {
        const response = await api.post("/auth/register", { email: email.trim(), username: username.trim(), password });
        setNotice(response.data.message); setMode("login"); setPassword("");
        return;
      }
      const response = await api.post("/auth/login", { username: username.trim(), password });
      const { access_token, refresh_token, username: authenticatedUsername } = response.data;
      if (!access_token || !refresh_token || !authenticatedUsername) throw new Error("The server returned an incomplete authentication response.");
      sessionStorage.setItem(AUTH_STORAGE_KEY, access_token);
      sessionStorage.setItem(REFRESH_STORAGE_KEY, refresh_token);
      sessionStorage.setItem(USERNAME_STORAGE_KEY, authenticatedUsername);
      setPassword(""); onAuthenticated(); toast.success("Signed in successfully.");
    } catch (err) { setError(getApiError(err)); }
    finally { setLoading(false); setConnectionStatus(""); }
  }

  return (
    <main className="login-screen"><section className="login-card">
      <div className="login-brand"><div className="login-logo"><Activity size={25} /></div><span>AGENT RELIABILITY LAB</span></div>
      <div className="login-heading"><div className="login-shield"><ShieldCheck size={22} /></div><h1>{mode === "register" ? "Create your workspace" : "Welcome back"}</h1><p>{mode === "register" ? "Create an account. Your datasets and evaluations stay private to your workspace." : "Sign in to access your evaluation workspace."}</p></div>
      <form onSubmit={handleSubmit} className="login-form">
        {mode === "register" && <><label htmlFor="register-email">Email address</label><div className="login-input-wrap"><Mail size={17}/><input id="register-email" type="email" autoComplete="email" placeholder="you@example.com" value={email} onChange={e=>setEmail(e.target.value)} required disabled={loading}/></div></>}
        <label htmlFor="account-username">{mode === "register" ? "Username" : "Email or username"}</label>
        <div className="login-input-wrap"><User size={17}/><input id="account-username" type="text" autoComplete="username" placeholder={mode === "register" ? "Choose a username" : "Enter your email or username"} value={username} onChange={e=>setUsername(e.target.value)} required disabled={loading}/></div>
        <label htmlFor="account-password">Password</label>
        <div className="login-input-wrap"><LockKeyhole size={17}/><input id="account-password" type={showPassword?"text":"password"} autoComplete={mode === "register"?"new-password":"current-password"} placeholder={mode === "register"?"At least 12 characters":"Enter your password"} minLength={mode === "register"?12:1} value={password} onChange={e=>setPassword(e.target.value)} required disabled={loading}/><button type="button" className="login-password-toggle" onClick={()=>setShowPassword(v=>!v)} aria-label={showPassword?"Hide password":"Show password"}>{showPassword?<EyeOff size={17}/>:<Eye size={17}/>}</button></div>
        {connectionStatus && <div className="login-connection-status" role="status"><Activity size={15} className="spin"/><span>{connectionStatus}</span></div>}
        {error && <div className="login-error" role="alert">{error}</div>}{notice && <div className="login-connection-status" role="status">{notice}</div>}
        <button type="submit" className="login-submit" disabled={loading}>{loading?"Please wait...":mode==="register"?"Create account":"Sign in"}</button>
      </form>
      <div className="login-footer"><LockKeyhole size={14}/><span>Email verification required · Private workspaces</span></div>
      {mode === "login" && <div style={{width:"100%",marginTop:12}}>
        {!resendMode ? <button type="button" className="text-button" style={{width:"100%"}} onClick={()=>{setResendMode(true);setError("");setNotice("");}}>Resend verification email</button> : <form onSubmit={handleResendVerification} className="login-form" style={{marginTop:10}}>
          <label htmlFor="resend-email">Email address</label>
          <div className="login-input-wrap"><Mail size={17}/><input id="resend-email" type="email" autoComplete="email" placeholder="you@example.com" value={resendEmail} onChange={e=>setResendEmail(e.target.value)} required disabled={loading}/></div>
          <button type="submit" className="login-submit" disabled={loading}>{loading?"Please wait...":"Send new verification link"}</button>
          <button type="button" className="text-button" style={{width:"100%"}} onClick={()=>{setResendMode(false);setError("");setNotice("");}}>Cancel</button>
        </form>}
      </div>}
      <button type="button" className="text-button" style={{width:"100%",marginTop:14}} onClick={()=>{setMode(mode==="login"?"register":"login");setResendMode(false);setError("");setNotice("");}}>{mode==="login"?"New here? Create an account":"Already registered? Sign in"}</button>
    </section></main>
  );
}

// main.jsx
import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import App from "./App";
import { AuthProvider } from "./context/AuthContext";  // <-- importe ton AuthProvider

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <BrowserRouter>
      <AuthProvider>   {/* ✅ Ici on englobe App */}
        <App />
      </AuthProvider>
    </BrowserRouter>
  </React.StrictMode>
);

import React, { useState } from "react";
import UploadBox from "./components/UploadBox";
import Login from "./components/Login";
import Signup from "./components/Signup";
import Navbar from "./components/Navbar";
import JobMatchPage from "./components/JobMatchPage";
import "./App.css";

function App() {
  const [page, setPage] = useState("login");
  const [resumeData, setResumeData] = useState(null);
  const [analysisResult, setAnalysisResult] = useState(null);

  return (
    <div className="app-container">

      {/* LOGIN */}
      {page === "login" && <Login setPage={setPage} />}

      {/* SIGNUP */}
      {page === "signup" && <Signup setPage={setPage} />}

      {/* UPLOAD RESUME */}
      {page === "upload" && (
        <>
          <Navbar setPage={setPage} />
          <UploadBox 
            setPage={setPage} 
            setResumeData={setResumeData}
          />
        </>
      )}

      {/* ATS JOB MATCH (MAIN FEATURE) */}
      {page === "jobmatch" && (
        <>
          <Navbar setPage={setPage} />
          <JobMatchPage 
            resumeData={resumeData}
            analysisResult={analysisResult}
            setAnalysisResult={setAnalysisResult}
          />
        </>
      )}

    </div>
  );
}

export default App;
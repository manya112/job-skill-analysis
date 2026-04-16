import React, { useState } from "react";
import axios from "axios";

export default function Analyzer() {
  const [file, setFile] = useState(null);
  const [role, setRole] = useState("");
  const [result, setResult] = useState(null);
  const [score, setScore] = useState(0);

  const generateScores = (data) => {
    const text = (data.resume_text || "").toLowerCase();
    const matchedSkills = data.matched || [];

    let keywordScore = Math.min(matchedSkills.length * 15, 100);

    let wordCount = text.split(/\s+/).length;
    let atsScore = 0;

    if (wordCount > 300) atsScore += 40;
    if (matchedSkills.length > 2) atsScore += 30;
    if (text.includes("project")) atsScore += 15;
    if (text.includes("experience")) atsScore += 15;

    let formatScore = 0;
    if (text.includes("education")) formatScore += 25;
    if (text.includes("skills")) formatScore += 25;
    if (text.includes("project")) formatScore += 25;
    if (text.includes("experience")) formatScore += 25;

    let experienceScore = text.includes("experience") ? 80 : 40;

    return {
      keywordScore,
      atsScore: Math.min(atsScore, 100),
      formatScore,
      experienceScore,
    };
  };

  const handleUpload = async () => {
    if (!file || !role) {
      alert("Upload resume & enter role");
      return;
    }

    const formData = new FormData();
    formData.append("resume", file);
    formData.append("role", role);

    try {
      const res = await axios.post(
        "http://127.0.0.1:5000/analyze",
        formData
      );

      const backendData = res.data;

      // ✅ SAFETY FIX (avoid undefined)
      const cleanData = {
        skills: backendData.skills || [],
        matched: backendData.matched || [],
        missing: backendData.missing || [],
        insights: backendData.insights || [],
        suggestions: backendData.suggestions || [],
        resume_text: backendData.resume_text || "",
      };

      const scores = generateScores(cleanData);

      const finalData = {
        ...cleanData,
        ...scores,
      };

      setResult(finalData);

      const overallScore = Math.round(
        scores.keywordScore * 0.4 +
        scores.atsScore * 0.3 +
        scores.formatScore * 0.2 +
        scores.experienceScore * 0.1
      );

      setScore(overallScore);

      localStorage.setItem("analysisResult", JSON.stringify(finalData));

    } catch (err) {
      console.error(err);
      alert("Error uploading file");
    }
  };

  return (
    <div style={{ padding: "20px" }}>
      <h2>🚀 Resume Analyzer</h2>

      <input type="file" onChange={(e) => setFile(e.target.files[0])} />
      <br /><br />

      <input
        type="text"
        placeholder="Enter role"
        value={role}
        onChange={(e) => setRole(e.target.value)}
      />
      <br /><br />

      <button onClick={handleUpload}>Analyze</button>

      {/* SCORE */}
      {score > 0 && (
        <div style={{ marginTop: "20px" }}>
          <h3>Overall Score: {score}%</h3>
        </div>
      )}

      {result && (
        <div style={{ marginTop: "20px" }}>

          {/* SKILLS */}
          <h3>Detected Skills</h3>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "10px" }}>
            {result.skills.length > 0 ? (
              result.skills.map((skill, index) => (
                <span
                  key={index}
                  style={{
                    padding: "8px 14px",
                    borderRadius: "20px",
                    background: "#e0e7ff",
                    color: "#3730a3",
                    fontSize: "14px"
                  }}
                >
                  {skill}
                </span>
              ))
            ) : (
              <p>No skills detected</p>
            )}
          </div>

          {/* MATCHED */}
          <h3 style={{ marginTop: "20px" }}>Matched Skills</h3>
          <p>{result.matched.length > 0 ? result.matched.join(", ") : "None"}</p>

          {/* MISSING */}
          <h3>Missing Skills</h3>
          <p>{result.missing.length > 0 ? result.missing.join(", ") : "None"}</p>

          {/* AI INSIGHT */}
          <div style={{
            background: "#eef2ff",
            padding: "15px",
            borderRadius: "10px",
            marginTop: "20px"
          }}>
            <h3>💡 AI Insight</h3>
            {result.insights.length > 0 ? (
              result.insights.map((item, i) => (
                <p key={i}>• {item}</p>
              ))
            ) : (
              <p>• Improve your resume content</p>
            )}
          </div>

          {/* SUGGESTIONS */}
          <div style={{
            background: "#f8fafc",
            padding: "15px",
            borderRadius: "10px",
            marginTop: "20px"
          }}>
            <h3>📌 Suggestions</h3>
            {result.suggestions.length > 0 ? (
              result.suggestions.map((item, i) => (
                <p key={i}>• {item}</p>
              ))
            ) : (
              <p>• Add projects and improve portfolio</p>
            )}
          </div>

        </div>
      )}
    </div>
  );
}
